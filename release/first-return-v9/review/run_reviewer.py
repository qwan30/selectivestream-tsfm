"""Headless cross-vendor reviewer runner via agy and OpenAI Codex CLI protocols."""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import queue
import re
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

AGY_BIN = Path.home() / "AppData/Local/agy/bin/agy.exe"
AGENT = "aris-antigravity-review"
NODE_BIN = Path(r"C:\Program Files\nodejs\node.exe")
CODEX_JS = Path.home() / "AppData/Roaming/npm/node_modules/@openai/codex/bin/codex.js"
CODEX_PREAMBLE = (
    "STRICT SANDBOX INSTRUCTION: Do NOT run shell commands, do NOT search or read parent "
    "or user-home config directories (~/.gemini, ~/.codex, AGENTS.md, skills), and stay "
    "strictly within this prompt and your current working directory. All required "
    "materials and extracts are provided below.\n\n"
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def collect_seen_ids(roots: list[Path], exclude: Path) -> set[str]:
    seen: set[str] = set()
    for base in roots:
        if not base.exists():
            continue
        for p in base.rglob("*.json"):
            if p.resolve() == exclude.resolve():
                continue
            try:
                obj = json.loads(p.read_bytes())
            except (OSError, json.JSONDecodeError):
                continue
            if isinstance(obj, dict):
                tid = obj.get("conversation_id") or obj.get("threadId")
                if isinstance(tid, str) and tid:
                    seen.add(tid)
    return seen


def parse_selected_label(log_path: Path) -> str | None:
    if not log_path.is_file():
        return None
    text = log_path.read_text(encoding="utf-8", errors="replace")
    matches = re.findall(
        r'Propagating selected model override to backend: label="([^"\n]+)"', text
    )
    return matches[-1] if matches else None


def _run_agy(
    *,
    model: str,
    effort: str,
    cwd: Path,
    prompt_text: str,
    timeout: int,
) -> dict:
    if not AGY_BIN.is_file():
        raise FileNotFoundError(f"Missing agy binary: {AGY_BIN}")

    with tempfile.TemporaryDirectory(prefix="agy-call-") as tmpdir:
        tmp = Path(tmpdir)
        jsonl_path = tmp / "input.jsonl"
        log_path = tmp / "cli.log"
        jsonl_path.write_text(
            json.dumps(
                {"event": "user", "message": {"content": prompt_text}},
                ensure_ascii=False,
            )
            + "\n",
            encoding="utf-8",
        )
        cmd = [
            str(AGY_BIN),
            "--input-format",
            "stream-json",
            "--output-format",
            "stream-json",
            "--model",
            model,
            "--effort",
            effort,
            "--agent",
            AGENT,
            "--sandbox",
            "--disable-slash-commands",
            "--print-timeout",
            f"{timeout}s",
            "--log-file",
            str(log_path),
        ]
        with jsonl_path.open("rb") as stdin_stream:
            proc = subprocess.run(
                cmd,
                stdin=stdin_stream,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=str(cwd),
                timeout=timeout + 60,
            )
        selected_label = parse_selected_label(log_path)
        stdout_text = proc.stdout.decode("utf-8", errors="replace")
        stderr_text = proc.stderr.decode("utf-8", errors="replace")

    conv_id: str | None = None
    init_model: str | None = None
    result_obj: dict | None = None
    for raw_line in stdout_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(ev, dict):
            continue
        etype = ev.get("event")
        if etype == "init":
            conv_id = ev.get("conversation_id") or conv_id
            init_model = (ev.get("init") or {}).get("model")
        elif etype == "result":
            result_obj = ev.get("result") or {}
            conv_id = result_obj.get("conversation_id") or conv_id

    if proc.returncode != 0 or result_obj is None:
        raise RuntimeError(
            f"agy failed rc={proc.returncode}; stderr={stderr_text[-600:]}; stdout={stdout_text[-600:]}"
        )
    if result_obj.get("status") != "SUCCESS" or result_obj.get("error"):
        raise RuntimeError(f"agy error result: {result_obj}")
    content = str(result_obj.get("response") or "").strip()
    if not content:
        raise RuntimeError("agy returned empty response")
    if not conv_id:
        raise RuntimeError("agy did not return conversation_id")
    if init_model and init_model != model:
        raise RuntimeError(f"Model mismatch: requested {model}, got {init_model}")

    return {
        "backend": "agy",
        "model": init_model or model,
        "selectedModelLabel": selected_label,
        "threadId": conv_id,
        "duration_seconds": result_obj.get("duration_seconds"),
        "num_turns": result_obj.get("num_turns"),
        "usage": result_obj.get("usage"),
        "content": content,
    }


def _kill_proc_tree(proc: subprocess.Popen) -> None:
    if proc.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    else:
        proc.kill()


def _run_codex(
    *,
    model: str,
    effort: str,
    cwd: Path,
    prompt_text: str,
    timeout: int,
) -> dict:
    if not NODE_BIN.is_file():
        raise FileNotFoundError(f"Missing node binary: {NODE_BIN}")
    if not CODEX_JS.is_file():
        raise FileNotFoundError(f"Missing codex.js: {CODEX_JS}")

    codex_prompt = CODEX_PREAMBLE + prompt_text
    t0 = time.monotonic()

    with tempfile.TemporaryDirectory(prefix="codex-call-") as tmpdir:
        tmp = Path(tmpdir)
        prompt_in = tmp / "prompt.txt"
        last_msg_path = tmp / "last_message.txt"
        prompt_in.write_text(codex_prompt, encoding="utf-8")

        cmd = [
            str(NODE_BIN),
            str(CODEX_JS),
            "exec",
            "--skip-git-repo-check",
            "--ignore-user-config",
            "--ignore-rules",
            "--json",
            "--sandbox",
            "read-only",
            "--cd",
            str(cwd),
            "-m",
            model,
            "-c",
            "mcp_servers={}",
            "-c",
            "project_doc_max_bytes=0",
            "-c",
            f'model_reasoning_effort="{effort}"',
            "-o",
            str(last_msg_path),
            "-",
        ]

        q: queue.Queue[str | None] = queue.Queue()
        stderr_chunks: list[str] = []

        with prompt_in.open("rb") as stdin_stream:
            proc = subprocess.Popen(
                cmd,
                stdin=stdin_stream,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=str(cwd),
            )

        def _reader(stream, target_q: queue.Queue[str | None] | None, sink: list[str] | None):
            try:
                assert stream is not None
                for raw in iter(stream.readline, b""):
                    text = raw.decode("utf-8", errors="replace")
                    if target_q is not None:
                        target_q.put(text)
                    if sink is not None:
                        sink.append(text)
            finally:
                if target_q is not None:
                    target_q.put(None)

        t_out = threading.Thread(target=_reader, args=(proc.stdout, q, None), daemon=True)
        t_err = threading.Thread(target=_reader, args=(proc.stderr, None, stderr_chunks), daemon=True)
        t_out.start()
        t_err.start()

        thread_id: str | None = None
        agent_messages: list[str] = []
        usage: dict | None = None
        turn_completed = False
        turn_error: str | None = None
        raw_tail: list[str] = []
        deadline = t0 + timeout

        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                _kill_proc_tree(proc)
                raise TimeoutError(f"codex timed out after {timeout}s; tail={raw_tail[-10:]}")
            try:
                line = q.get(timeout=min(1.0, remaining))
            except queue.Empty:
                if proc.poll() is not None and turn_completed:
                    break
                continue
            if line is None:
                break
            stripped = line.strip()
            if not stripped:
                continue
            raw_tail.append(stripped)
            if len(raw_tail) > 40:
                raw_tail.pop(0)
            try:
                ev = json.loads(stripped)
            except json.JSONDecodeError:
                continue
            if not isinstance(ev, dict):
                continue
            etype = ev.get("type")
            if etype == "thread.started":
                thread_id = ev.get("thread_id") or thread_id
            elif etype in ("item.completed", "item.updated"):
                item = ev.get("item") or {}
                if item.get("type") == "agent_message" and isinstance(item.get("text"), str):
                    txt = item["text"].strip()
                    if txt:
                        agent_messages.append(txt)
            elif etype == "agent_message" and isinstance(ev.get("text"), str):
                txt = ev["text"].strip()
                if txt:
                    agent_messages.append(txt)
            elif etype == "turn.completed":
                usage = ev.get("usage")
                turn_completed = True
                break
            elif etype in ("turn.failed", "error"):
                turn_error = json.dumps(ev, ensure_ascii=False)
                break

        if turn_completed:
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                _kill_proc_tree(proc)
        else:
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                _kill_proc_tree(proc)

        t_out.join(timeout=2)
        t_err.join(timeout=2)
        stderr_text = "".join(stderr_chunks)

        last_msg_text = ""
        if last_msg_path.is_file():
            last_msg_text = last_msg_path.read_text(encoding="utf-8", errors="replace").strip()

    dt = round(time.monotonic() - t0, 3)
    if turn_error:
        raise RuntimeError(f"codex error event: {turn_error}; stderr={stderr_text[-600:]}")
    if not turn_completed:
        raise RuntimeError(
            f"codex failed rc={proc.returncode}; stderr={stderr_text[-600:]}; tail={raw_tail[-10:]}"
        )
    content = last_msg_text or (agent_messages[-1] if agent_messages else "")
    if not content:
        raise RuntimeError(f"codex returned empty response; tail={raw_tail[-10:]}")
    if not thread_id:
        raise RuntimeError("codex did not return thread_id")

    return {
        "backend": "codex",
        "model": model,
        "selectedModelLabel": f"OpenAI Codex ({model})",
        "threadId": thread_id,
        "duration_seconds": dt,
        "num_turns": 1,
        "usage": usage,
        "content": content,
    }


def run_call(
    *,
    model: str,
    effort: str,
    cwd: Path,
    prompt_text: str,
    timeout: int,
    out_dir: Path,
    label: str,
    seen_roots: list[Path],
    backend: str = "agy",
) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    resp_path = out_dir / f"{label}.response.json"
    md_path = out_dir / f"{label}.md"
    prompt_out = out_dir / f"{label}.prompt.txt"
    prompt_bytes = prompt_text.encode("utf-8")
    prompt_out.write_bytes(prompt_bytes)

    if backend == "agy":
        raw = _run_agy(
            model=model,
            effort=effort,
            cwd=cwd,
            prompt_text=prompt_text,
            timeout=timeout,
        )
    elif backend == "codex":
        raw = _run_codex(
            model=model,
            effort=effort,
            cwd=cwd,
            prompt_text=prompt_text,
            timeout=timeout,
        )
    else:
        raise ValueError(f"Unknown backend: {backend}")

    conv_id = raw["threadId"]
    seen = collect_seen_ids(seen_roots, resp_path)
    if conv_id in seen:
        raise RuntimeError(f"Duplicate conversation_id detected: {conv_id}")

    content = raw["content"]
    md_bytes = (content + "\n").encode("utf-8")
    md_path.write_bytes(md_bytes)

    record = {
        "label": label,
        "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "status": "SUCCESS",
        "backend": raw["backend"],
        "requested": model,
        "requestedModel": model,
        "model": raw["model"],
        "effort": effort,
        "selectedModelLabel": raw["selectedModelLabel"],
        "threadId": conv_id,
        "conversation_id": conv_id,
        "duration_seconds": raw["duration_seconds"],
        "num_turns": raw["num_turns"],
        "usage": raw["usage"],
        "cwd_files": sorted(p.name for p in cwd.iterdir()),
        "prompt_sha256": sha256_bytes(prompt_bytes),
        "response_sha256": sha256_bytes(md_bytes),
        "content": content,
    }
    resp_path.write_text(
        json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return record


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--backend", choices=["agy", "codex"], default="agy")
    parser.add_argument("--model", required=True)
    parser.add_argument("--effort", default="high")
    parser.add_argument("--cwd", type=Path, required=True)
    parser.add_argument("--prompt-file", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--label", required=True)
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--seen-dir", type=Path, action="append", default=[])
    args = parser.parse_args()

    prompt_text = args.prompt_file.read_text(encoding="utf-8")
    rec = run_call(
        backend=args.backend,
        model=args.model,
        effort=args.effort,
        cwd=args.cwd.resolve(),
        prompt_text=prompt_text,
        timeout=args.timeout,
        out_dir=args.out_dir.resolve(),
        label=args.label,
        seen_roots=[p.resolve() for p in args.seen_dir],
    )
    print(
        json.dumps(
            {
                "label": rec["label"],
                "model": rec["model"],
                "selectedModelLabel": rec["selectedModelLabel"],
                "threadId": rec["threadId"],
                "duration_seconds": rec["duration_seconds"],
                "prompt_sha256": rec["prompt_sha256"],
                "response_sha256": rec["response_sha256"],
            }
        )
    )


if __name__ == "__main__":
    main()
