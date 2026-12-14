#!/usr/bin/env python3
"""
codex_worker.py — BioFig Studio / Dual-Pipeline Unified Codex CLI Dispatcher

Purpose:
  Provide a stable, timeout-protected, sandboxed, low-noise wrapper around
  OpenAI Codex CLI (`codex exec`) for orchestrator dispatch across:
    1) Manuscript revision pipeline (Step 3 blind audit / Step 1 fallback / chapter red-team)
    2) Scientific figure pipeline (Step 5 SVG build/handoff / Step 6 multimodal visual audit)
    3) General engineering tasks (Quarto/Typst/Studio maintenance)

Design principles:
  - Dynamically locate the latest Windows Store `OpenAI.Codex_*` `codex.exe` (immune to app updates)
  - Pass prompts via UTF-8 stdin to avoid Windows 8,191-char command-line limits and quote escaping bugs
  - Enforce explicit sandboxes (`read-only` or `workspace-write`; never bypass sandbox)
  - Enforce hard wall-clock timeouts with full Windows process-tree termination
  - Write full raw logs to disk and emit only a concise <=10-line summary to stdout so
    the orchestrating orchestrator main window stays clean
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional


@dataclass(frozen=True)
class Profile:
    name: str
    model: str
    effort: str
    sandbox: str
    timeout_sec: int
    ephemeral: bool
    desc: str


PROFILES: Dict[str, Profile] = {
    "blind-audit": Profile(
        name="blind-audit",
        model="gpt-6.3-astra",
        effort="high",
        sandbox="read-only",
        timeout_sec=300,
        ephemeral=True,
        desc="Manuscript Step 3 blind audit / Step 1 fallback (read-only)",
    ),
    "redteam": Profile(
        name="redteam",
        model="gpt-6.3-astra",
        effort="xhigh",
        sandbox="read-only",
        timeout_sec=480,
        ephemeral=True,
        desc="Disputed revision / whole-chapter red-team review (read-only)",
    ),
    "fig-audit": Profile(
        name="fig-audit",
        model="gpt-6.3-astra",
        effort="high",
        sandbox="read-only",
        timeout_sec=300,
        ephemeral=True,
        desc="Figure Step 6 multimodal visual+scientific audit with -i tiles (read-only)",
    ),
    "fig-build": Profile(
        name="fig-build",
        model="gpt-6.2-sol",
        effort="medium",
        sandbox="workspace-write",
        timeout_sec=240,
        ephemeral=False,
        desc="Figure Step 5 SVG build & BioFig Studio handoff edits (workspace-write)",
    ),
    "fig-arch": Profile(
        name="fig-arch",
        model="gpt-6.3-astra",
        effort="high",
        sandbox="workspace-write",
        timeout_sec=360,
        ephemeral=False,
        desc="Complex panel first-draft geometry/layout architecture or hard debugging",
    ),
    "code-fast": Profile(
        name="code-fast",
        model="gpt-6.2-sol",
        effort="medium",
        sandbox="workspace-write",
        timeout_sec=240,
        ephemeral=False,
        desc="Routine scripting, .qmd anchors, Quarto/Typst & Studio coding",
    ),
}

ALLOWED_SANDBOXES = ("read-only", "workspace-write")
ALLOWED_EFFORTS = ("low", "medium", "high", "xhigh", "max", "ultra")

# Paths that must NEVER be granted write access via workspace-write --cwd or --add-dir
_SELF_SKILL_ROOT = Path(__file__).resolve().parent.parent
_ENV_DENY = tuple(
    Path(p.strip()) for p in os.environ.get("CODEX_WRITE_DENY", "").split(os.pathsep) if p.strip()
)
_GLOBAL_WRITE_DENY = (
    Path.home() / "Desktop",
) + _ENV_DENY
# Additional paths forbidden to figure build/arch workers (prevents modifying linter/handoff tools)
_FIG_WRITE_DENY = (
    _SELF_SKILL_ROOT,
)


def _paths_overlap(candidate: Path, protected: Path) -> bool:
    """Return True if candidate equals, is inside, or is a parent ancestor of protected."""
    c = candidate.resolve()
    p = protected.resolve()
    if c == p:
        return True
    return (p in c.parents) or (c in p.parents)


def _validate_sandbox_and_paths(
    *,
    profile: Profile,
    sandbox: str,
    cwd: Path,
    extra_dirs: List[Path],
) -> None:
    if profile.sandbox == "read-only":
        if sandbox != "read-only":
            raise ValueError(
                f"Profile '{profile.name}' is locked to read-only sandbox; refusing --sandbox '{sandbox}'."
            )
        if extra_dirs:
            raise ValueError(
                f"Profile '{profile.name}' is read-only and does not accept writable --add-dir grants."
            )
        return

    # Write-capable profiles: enforce write-radius guardrails
    deny_list = list(_GLOBAL_WRITE_DENY)
    if profile.name in ("fig-build", "fig-arch"):
        deny_list.extend(_FIG_WRITE_DENY)

    for label, target in [("cwd", cwd)] + [("add-dir", d) for d in extra_dirs]:
        for protected in deny_list:
            if _paths_overlap(target, protected):
                raise ValueError(
                    f"Refusing writable --{label} '{target}' for profile '{profile.name}': "
                    f"overlaps protected path '{protected}'."
                )


def _version_tuple(path_str: str) -> tuple:
    m = re.search(r"OpenAI\.Codex_([0-9.]+)_", path_str, re.IGNORECASE)
    if not m:
        return (0,)
    parts = []
    for p in m.group(1).split("."):
        try:
            parts.append(int(p))
        except ValueError:
            parts.append(0)
    return tuple(parts)


def find_codex_exe() -> Optional[Path]:
    """Locate the newest available codex.exe dynamically."""
    env_p = os.environ.get("CODEX_CLI_PATH", "").strip()
    if env_p and Path(env_p).is_file():
        return Path(env_p)

    # Prefer Windows Store OpenAI.Codex_* newest package first
    store_candidates = glob.glob(
        r"C:\Program Files\WindowsApps\OpenAI.Codex_*\app\resources\codex.exe"
    )
    valid = [p for p in store_candidates if Path(p).is_file()]
    if valid:
        valid.sort(key=lambda p: (_version_tuple(p), os.path.getmtime(p)), reverse=True)
        return Path(valid[0])

    # Fallback: PATH
    which_p = shutil.which("codex")
    if which_p and Path(which_p).is_file():
        return Path(which_p)

    # Last resort: query AppxPackage on Windows
    if os.name == "nt":
        try:
            cp = subprocess.run(
                [
                    "powershell",
                    "-NoProfile",
                    "-Command",
                    "(Get-AppxPackage OpenAI.Codex | Sort-Object Version -Descending | Select-Object -First 1).InstallLocation",
                ],
                capture_output=True,
                text=True,
                timeout=8,
                encoding="utf-8",
                errors="replace",
            )
            loc = cp.stdout.strip()
            if loc:
                cand = Path(loc) / "app" / "resources" / "codex.exe"
                if cand.is_file():
                    return cand
        except Exception:
            pass
    return None


def _kill_tree(proc: subprocess.Popen) -> None:
    try:
        if os.name == "nt":
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=10,
            )
        else:
            proc.kill()
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass


def build_prompt(args: argparse.Namespace) -> str:
    parts: List[str] = []
    if args.prompt_file:
        pf = Path(args.prompt_file)
        if not pf.is_file():
            raise FileNotFoundError(f"Prompt file not found: {pf}")
        parts.append(pf.read_text(encoding="utf-8", errors="replace").strip())
    if args.prompt:
        parts.append(args.prompt.strip())
    if args.append_prompt:
        parts.append(args.append_prompt.strip())
    text = "\n\n".join(p for p in parts if p)
    if not text:
        raise ValueError("Empty prompt: provide --prompt-file and/or --prompt")
    return text


def run_codex_worker(
    *,
    profile_name: str,
    prompt_text: str,
    cwd: Path,
    out_file: Path,
    images: Optional[List[Path]] = None,
    add_dirs: Optional[List[Path]] = None,
    model_override: Optional[str] = None,
    effort_override: Optional[str] = None,
    sandbox_override: Optional[str] = None,
    timeout_override: Optional[int] = None,
    ephemeral_override: Optional[bool] = None,
    output_schema: Optional[Path] = None,
    log_file: Optional[Path] = None,
    dry_run_cmd: bool = False,
) -> dict:
    if profile_name not in PROFILES:
        raise ValueError(f"Unknown profile '{profile_name}'. Choices: {', '.join(PROFILES)}")
    prof = PROFILES[profile_name]

    model = model_override or prof.model
    effort = effort_override or prof.effort
    sandbox = sandbox_override or prof.sandbox
    timeout_sec = timeout_override if timeout_override is not None else prof.timeout_sec
    ephemeral = prof.ephemeral if ephemeral_override is None else ephemeral_override

    if sandbox not in ALLOWED_SANDBOXES:
        raise ValueError(f"Disallowed sandbox '{sandbox}'. Allowed: {ALLOWED_SANDBOXES}")
    if effort not in ALLOWED_EFFORTS:
        raise ValueError(f"Unknown reasoning effort '{effort}'. Allowed: {ALLOWED_EFFORTS}")
    if timeout_sec <= 0:
        raise ValueError(f"timeout_sec must be > 0 (got {timeout_sec})")

    codex_exe = find_codex_exe()
    if not codex_exe:
        raise FileNotFoundError(
            "Could not locate codex.exe (checked CODEX_CLI_PATH, WindowsApps OpenAI.Codex_*, and PATH)."
        )

    cwd = cwd.resolve()
    if not cwd.is_dir():
        raise NotADirectoryError(f"Working directory does not exist: {cwd}")

    out_file = out_file.resolve()
    out_file.parent.mkdir(parents=True, exist_ok=True)
    if log_file is None:
        log_file = out_file.with_suffix(out_file.suffix + ".codex.log")
    else:
        log_file = log_file.resolve()
        log_file.parent.mkdir(parents=True, exist_ok=True)

    img_paths: List[Path] = []
    for p in images or []:
        rp = p.resolve()
        if not rp.is_file():
            raise FileNotFoundError(f"Image file not found: {rp}")
        img_paths.append(rp)

    extra_dirs: List[Path] = []
    for d in add_dirs or []:
        rd = d.resolve()
        if not rd.is_dir():
            raise NotADirectoryError(f"Additional directory not found: {rd}")
        extra_dirs.append(rd)

    _validate_sandbox_and_paths(
        profile=prof,
        sandbox=sandbox,
        cwd=cwd,
        extra_dirs=extra_dirs,
    )

    cmd: List[str] = [
        str(codex_exe),
        "exec",
        "-m",
        model,
        "-c",
        f'model_reasoning_effort="{effort}"',
        "-s",
        sandbox,
        "-C",
        str(cwd),
        "--skip-git-repo-check",
        "--color",
        "never",
        "-o",
        str(out_file),
    ]
    if ephemeral:
        cmd.append("--ephemeral")
    if output_schema:
        sp = output_schema.resolve()
        if not sp.is_file():
            raise FileNotFoundError(f"Output schema not found: {sp}")
        cmd.extend(["--output-schema", str(sp)])
    for d in extra_dirs:
        cmd.extend(["--add-dir", str(d)])
    for img in img_paths:
        cmd.extend(["-i", str(img)])
    cmd.append("-")  # Read prompt from stdin

    if dry_run_cmd:
        return {
            "status": "DRY_RUN",
            "codex_exe": str(codex_exe),
            "profile": profile_name,
            "model": model,
            "effort": effort,
            "sandbox": sandbox,
            "timeout_sec": timeout_sec,
            "cwd": str(cwd),
            "out_file": str(out_file),
            "log_file": str(log_file),
            "images": [str(p) for p in img_paths],
            "cmd": cmd,
            "prompt_chars": len(prompt_text),
        }

    # Remove stale out_file before running so we never mistake an old file for a new result
    if out_file.exists():
        out_file.unlink()

    t0 = time.monotonic()
    timed_out = False
    rc = -1
    stdout_txt = ""
    stderr_txt = ""

    env = os.environ.copy()
    env.setdefault("PYTHONIOENCODING", "utf-8")

    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=str(cwd),
        env=env,
    )
    try:
        out_b, err_b = proc.communicate(
            input=prompt_text.encode("utf-8"), timeout=timeout_sec
        )
        rc = proc.returncode
        stdout_txt = out_b.decode("utf-8", errors="replace")
        stderr_txt = err_b.decode("utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        timed_out = True
        _kill_tree(proc)
        try:
            out_b, err_b = proc.communicate(timeout=5)
            stdout_txt = out_b.decode("utf-8", errors="replace")
            stderr_txt = err_b.decode("utf-8", errors="replace")
        except Exception:
            pass
        rc = 124

    elapsed = round(time.monotonic() - t0, 1)

    log_payload = (
        f"=== CODEX WORKER LOG ===\n"
        f"exe={codex_exe}\n"
        f"profile={profile_name} model={model} effort={effort} sandbox={sandbox}\n"
        f"cwd={cwd}\n"
        f"images={[str(p) for p in img_paths]}\n"
        f"elapsed={elapsed}s rc={rc} timed_out={timed_out}\n"
        f"\n--- STDOUT ---\n{stdout_txt}\n"
        f"\n--- STDERR ---\n{stderr_txt}\n"
    )
    log_file.write_text(log_payload, encoding="utf-8")

    out_exists = out_file.is_file() and out_file.stat().st_size > 0
    first_lines: List[str] = []
    out_bytes = 0
    if out_exists:
        raw_out = out_file.read_text(encoding="utf-8", errors="replace")
        out_bytes = len(raw_out.encode("utf-8"))
        for ln in raw_out.splitlines():
            s = ln.strip()
            if s:
                first_lines.append(s[:160])
            if len(first_lines) >= 3:
                break

    status = "OK"
    if timed_out:
        status = "TIMEOUT"
    elif rc != 0:
        status = "ERROR"
    elif not out_exists:
        status = "EMPTY_OUT"

    return {
        "status": status,
        "rc": rc,
        "elapsed_sec": elapsed,
        "profile": profile_name,
        "model": model,
        "effort": effort,
        "sandbox": sandbox,
        "out_file": str(out_file),
        "out_bytes": out_bytes,
        "log_file": str(log_file),
        "images_count": len(img_paths),
        "preview": first_lines,
        "codex_exe": str(codex_exe),
    }


def cmd_doctor() -> int:
    exe = find_codex_exe()
    if not exe:
        print("CODEX_DOCTOR_FAIL | codex.exe not found")
        return 2
    try:
        cp = subprocess.run(
            [str(exe), "--version"],
            capture_output=True,
            text=True,
            timeout=10,
            encoding="utf-8",
            errors="replace",
        )
        ver = (cp.stdout or cp.stderr).strip()
    except Exception as e:
        print(f"CODEX_DOCTOR_FAIL | exe={exe} | err={e}")
        return 2
    print(f"CODEX_DOCTOR_OK | ver={ver}")
    print(f"  EXE      : {exe}")
    print(f"  PROFILES : {', '.join(f'{k}({v.model}/{v.effort}/{v.sandbox})' for k, v in PROFILES.items())}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(
        description="Unified Antigravity -> Codex CLI worker wrapper (balanced tiering + sandbox + hard timeout)"
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor", help="Check codex.exe path, version, and built-in profiles")

    pr = sub.add_parser("run", help="Run a single non-interactive codex exec task")
    pr.add_argument("--profile", required=True, choices=list(PROFILES.keys()))
    pr.add_argument("--cwd", required=True, help="Working directory for codex exec (-C)")
    pr.add_argument("--out", required=True, help="Output file for final assistant message (-o)")
    pr.add_argument("--prompt-file", help="Path to UTF-8 markdown/text prompt file")
    pr.add_argument("--prompt", help="Inline prompt text")
    pr.add_argument("--append-prompt", help="Extra instructions appended after --prompt-file/--prompt")
    pr.add_argument("-i", "--image", action="append", default=[], help="Attach image file (repeatable)")
    pr.add_argument("--add-dir", action="append", default=[], help="Additional accessible directory (repeatable)")
    pr.add_argument("--model", help="Override profile model")
    pr.add_argument("--effort", choices=list(ALLOWED_EFFORTS), help="Override reasoning effort")
    pr.add_argument("--sandbox", choices=list(ALLOWED_SANDBOXES), help="Override sandbox policy")
    pr.add_argument("--timeout", type=int, help="Override hard timeout seconds")
    pr.add_argument("--ephemeral", dest="ephemeral", action="store_true", default=None)
    pr.add_argument("--persist-session", dest="ephemeral", action="store_false")
    pr.add_argument("--output-schema", help="Optional JSON schema file for structured output")
    pr.add_argument("--log-file", help="Explicit log path (default: <out>.codex.log)")
    pr.add_argument("--dry-run-cmd", action="store_true", help="Print resolved command without executing")
    pr.add_argument("--json", dest="as_json", action="store_true", help="Print machine-readable JSON summary")

    args = p.parse_args()
    if args.cmd == "doctor":
        return cmd_doctor()

    try:
        prompt_text = build_prompt(args)
        res = run_codex_worker(
            profile_name=args.profile,
            prompt_text=prompt_text,
            cwd=Path(args.cwd),
            out_file=Path(args.out),
            images=[Path(x) for x in args.image],
            add_dirs=[Path(x) for x in args.add_dir],
            model_override=args.model,
            effort_override=args.effort,
            sandbox_override=args.sandbox,
            timeout_override=args.timeout,
            ephemeral_override=args.ephemeral,
            output_schema=Path(args.output_schema) if args.output_schema else None,
            log_file=Path(args.log_file) if args.log_file else None,
            dry_run_cmd=args.dry_run_cmd,
        )
    except Exception as e:
        print(f"CODEX_WORKER_ERROR | {type(e).__name__}: {e}", file=sys.stderr)
        return 3

    if args.as_json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif res["status"] == "DRY_RUN":
        print(f"CODEX_DRY_RUN | profile={res['profile']} | model={res['model']} ({res['effort']}) | sandbox={res['sandbox']}")
        print(f"  EXE    : {res['codex_exe']}")
        print(f"  OUT    : {res['out_file']}")
        print(f"  IMAGES : {len(res['images'])} | PROMPT_CHARS={res['prompt_chars']}")
    else:
        print(
            f"CODEX_WORKER_{res['status']} | profile={res['profile']} | model={res['model']}({res['effort']}) "
            f"| sandbox={res['sandbox']} | rc={res['rc']} | elapsed={res['elapsed_sec']}s | bytes={res['out_bytes']}"
        )
        print(f"  OUT : {res['out_file']}")
        print(f"  LOG : {res['log_file']}")
        for idx, line in enumerate(res.get("preview") or [], 1):
            print(f"  L{idx}  : {line}")

    if res["status"] in ("OK", "DRY_RUN"):
        return 0
    if res["status"] == "TIMEOUT":
        return 124
    return int(res.get("rc") or 2) or 2


if __name__ == "__main__":
    sys.exit(main())
