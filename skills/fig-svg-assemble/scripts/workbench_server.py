# -*- coding: utf-8 -*-
"""Universal Local Lightweight Live Server for fig-svg-assemble Workbench (v2.0).

Zero external dependencies (Python stdlib ThreadingHTTPServer only).
Provides:
  - GET  /                   -> Live Workbench HTML
  - GET  /api/health         -> Server status & bound fixed file
  - GET  /api/versions       -> List historical *overrides*.json files in work_dir
  - GET  /api/version?name=  -> Read a historical overrides JSON file
  - POST /api/save           -> Atomic single-file overwrite to fixed overrides JSON
  - POST /api/save-as        -> Create a new versioned snapshot JSON file
  - POST /api/rebuild        -> Save fixed file + execute rebuild script + return fresh SVG & config
  - POST /api/export-offline -> Generate & return standalone zero-dependency offline HTML
"""
from __future__ import annotations

import argparse
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from build_workbench import normalize_inline_svg, render_workbench_html  # noqa: E402

SAFE_FILENAME_RE = re.compile(r"^[A-Za-z0-9._\-\u4e00-\u9fff]+\.json$")


def _validate_json_filename(name: str) -> str:
    clean = (name or "").strip()
    if not clean:
        raise ValueError("文件名不能为空")
    if not clean.lower().endswith(".json"):
        clean += ".json"
    if "/" in clean or "\\" in clean or ".." in clean or not SAFE_FILENAME_RE.match(clean):
        raise ValueError(f"非法文件名（仅允许当前目录内安全 .json 文件名）: {clean}")
    return clean


def _atomic_write_text(target: Path, content: str) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".wb_tmp_", suffix=".json", dir=str(target.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(content)
        os.replace(tmp_name, target)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def create_server(
    *,
    work_dir: Path,
    svg_path: Path,
    config_path: Path | None,
    fixed_file: str = "layout_overrides_working.json",
    rebuild_script: Path | None = None,
    master_dir: Path | None = None,
    title: str | None = None,
    fig_id: str | None = None,
    host: str = "127.0.0.1",
    port: int = 8765,
) -> ThreadingHTTPServer:
    work_dir = work_dir.resolve()
    svg_path = svg_path.resolve()
    config_path = config_path.resolve() if config_path else None
    rebuild_script = rebuild_script.resolve() if rebuild_script else None
    fixed_name = _validate_json_filename(fixed_file)
    rebuild_lock = threading.Lock()

    class WorkbenchHandler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args: Any) -> None:
            sys.stdout.write(f"[workbench] {self.address_string()} - {fmt % args}\n")
            sys.stdout.flush()

        def _send_json(self, code: int, payload: dict[str, Any]) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)

        def _send_html(self, code: int, html: str) -> None:
            raw = html.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)

        def _read_json_body(self) -> dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0") or "0")
            if length > 20 * 1024 * 1024:
                raise ValueError("请求体过大")
            raw = self.rfile.read(length) if length > 0 else b"{}"
            return json.loads(raw.decode("utf-8"))

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            path = parsed.path

            if path == "/" or path == "/index.html":
                html = render_workbench_html(
                    svg_path=svg_path,
                    config_path=config_path,
                    master_dir=master_dir,
                    title=title,
                    fig_id=fig_id,
                    mode="live",
                    fixed_save_file=fixed_name,
                    has_rebuild=bool(rebuild_script and rebuild_script.exists()),
                    api_base="",
                )
                self._send_html(200, html)
                return

            if path == "/api/health":
                self._send_json(
                    200,
                    {
                        "ok": True,
                        "mode": "live",
                        "work_dir": str(work_dir),
                        "svg": svg_path.name,
                        "fixed_file": fixed_name,
                        "has_rebuild": bool(rebuild_script and rebuild_script.exists()),
                    },
                )
                return

            if path == "/api/versions":
                files = []
                for p in work_dir.glob("*.json"):
                    low = p.name.lower()
                    if "override" in low or p.name == fixed_name:
                        st = p.stat()
                        files.append({"name": p.name, "size": st.st_size, "mtime": st.st_mtime})
                files.sort(key=lambda x: x["mtime"], reverse=True)
                self._send_json(200, {"ok": True, "files": files})
                return

            if path == "/api/version":
                qs = parse_qs(parsed.query)
                req_name = (qs.get("name") or [""])[0]
                try:
                    safe = _validate_json_filename(req_name)
                    target = (work_dir / safe).resolve()
                    if target.parent != work_dir or not target.exists():
                        self._send_json(404, {"ok": False, "error": f"未找到文件: {safe}"})
                        return
                    data = json.loads(target.read_text(encoding="utf-8"))
                    self._send_json(200, {"ok": True, "name": safe, "data": data})
                except Exception as exc:
                    self._send_json(400, {"ok": False, "error": str(exc)})
                return

            self._send_json(404, {"ok": False, "error": "Not found"})

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            path = parsed.path

            if path == "/api/save":
                try:
                    body = self._read_json_body()
                    safe = _validate_json_filename(body.get("filename") or fixed_name)
                    content = body.get("content")
                    if not isinstance(content, str):
                        content = json.dumps(content, ensure_ascii=False, indent=2)
                    # Validate valid JSON before overwriting
                    json.loads(content)
                    target = (work_dir / safe).resolve()
                    if target.parent != work_dir:
                        raise ValueError("不允许越界写入")
                    _atomic_write_text(target, content)
                    self._send_json(200, {"ok": True, "filename": safe, "path": str(target), "bytes": len(content.encode("utf-8"))})
                except Exception as exc:
                    self._send_json(400, {"ok": False, "error": str(exc)})
                return

            if path == "/api/save-as":
                try:
                    body = self._read_json_body()
                    safe = _validate_json_filename(body.get("filename") or "")
                    content = body.get("content")
                    if not isinstance(content, str):
                        content = json.dumps(content, ensure_ascii=False, indent=2)
                    json.loads(content)
                    target = (work_dir / safe).resolve()
                    if target.parent != work_dir:
                        raise ValueError("不允许越界写入")
                    _atomic_write_text(target, content)
                    self._send_json(200, {"ok": True, "filename": safe, "path": str(target)})
                except Exception as exc:
                    self._send_json(400, {"ok": False, "error": str(exc)})
                return

            if path == "/api/rebuild":
                if not rebuild_script or not rebuild_script.exists():
                    self._send_json(400, {"ok": False, "error": "未配置后端重渲染脚本"})
                    return
                with rebuild_lock:
                    try:
                        body = self._read_json_body()
                        safe = _validate_json_filename(body.get("filename") or fixed_name)
                        content = body.get("content")
                        if not isinstance(content, str):
                            content = json.dumps(content, ensure_ascii=False, indent=2)
                        json.loads(content)
                        target = (work_dir / safe).resolve()
                        _atomic_write_text(target, content)

                        cmd = [sys.executable, str(rebuild_script), "--overrides", str(target), "--commit-spec"]
                        proc = subprocess.run(
                            cmd,
                            cwd=str(work_dir),
                            capture_output=True,
                            text=True,
                            encoding="utf-8",
                            errors="replace",
                            timeout=90,
                        )
                        if proc.returncode != 0:
                            err_msg = (proc.stderr or proc.stdout or "").strip()[-600:]
                            self._send_json(500, {"ok": False, "error": f"重建脚本返回码 {proc.returncode}: {err_msg}"})
                            return

                        svg_inline, _ = normalize_inline_svg(svg_path.read_text(encoding="utf-8"))
                        cfg_obj = json.loads(config_path.read_text(encoding="utf-8")) if (config_path and config_path.exists()) else {}
                        self._send_json(
                            200,
                            {
                                "ok": True,
                                "filename": safe,
                                "svg_inline": svg_inline,
                                "cfg": cfg_obj,
                                "log": (proc.stdout or "").strip()[-400:],
                            },
                        )
                    except subprocess.TimeoutExpired:
                        self._send_json(504, {"ok": False, "error": "后端重渲染超时（>90s）"})
                    except Exception as exc:
                        self._send_json(500, {"ok": False, "error": str(exc)})
                return

            if path == "/api/export-offline":
                try:
                    html = render_workbench_html(
                        svg_path=svg_path,
                        config_path=config_path,
                        master_dir=master_dir,
                        title=title,
                        fig_id=fig_id,
                        mode="offline",
                        fixed_save_file=fixed_name,
                        has_rebuild=False,
                    )
                    self._send_html(200, html)
                except Exception as exc:
                    self._send_json(500, {"ok": False, "error": str(exc)})
                return

            self._send_json(404, {"ok": False, "error": "Not found"})

    # Find available port if requested port is busy (unless port == 0)
    bind_port = port
    if bind_port != 0:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex((host, bind_port)) == 0:
                bind_port = 0

    server = ThreadingHTTPServer((host, bind_port), WorkbenchHandler)
    return server


def main() -> None:
    parser = argparse.ArgumentParser(description="Start local live server for fig-svg-assemble workbench.")
    parser.add_argument("--dir", type=Path, required=True, help="Figure working directory")
    parser.add_argument("--svg", type=Path, required=True, help="Figure SVG path")
    parser.add_argument("--config", type=Path, default=None, help="Figure layout_config.json path")
    parser.add_argument("--fixed-file", type=str, default="layout_overrides_working.json", help="Fixed single-file overwrite target")
    parser.add_argument("--rebuild-script", type=Path, default=None, help="Optional Python rebuild script (--overrides X --commit-spec)")
    parser.add_argument("--master-dir", type=Path, default=None, help="Master cell SVG library directory")
    parser.add_argument("--title", type=str, default=None, help="Window title")
    parser.add_argument("--fig-id", type=str, default=None, help="Stable figure ID")
    parser.add_argument("--port", type=int, default=8765, help="Preferred TCP port (0 = auto)")
    parser.add_argument("--no-open", action="store_true", help="Do not auto-open browser")
    args = parser.parse_args()

    srv = create_server(
        work_dir=args.dir,
        svg_path=args.svg,
        config_path=args.config,
        fixed_file=args.fixed_file,
        rebuild_script=args.rebuild_script,
        master_dir=args.master_dir,
        title=args.title,
        fig_id=args.fig_id,
        port=args.port,
    )
    actual_port = srv.server_address[1]
    url = f"http://127.0.0.1:{actual_port}/"
    print(f"WORKBENCH_LIVE_URL={url}")
    print(f"FIXED_SAVE_FILE={(args.dir.resolve() / args.fixed_file)}")
    sys.stdout.flush()
    if not args.no_open:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nWorkbench server stopped.")
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
