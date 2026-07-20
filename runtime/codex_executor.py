from __future__ import annotations

import json
import os
import subprocess
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable, Mapping, Sequence


@dataclass(frozen=True)
class CodexExecutionResult:
    ok: bool
    returncode: int
    timed_out: bool
    model: str
    provider: str
    workdir: str
    elapsed_ms: int
    stdout: str
    stderr: str
    last_message: str
    execution_authority: str = "execution-fabric"

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


Runner = Callable[..., subprocess.CompletedProcess[str]]


class CodexCliTestExecutor:
    """Bounded, read-only Codex CLI test executor using Ollama by default."""

    def __init__(
        self,
        *,
        command: str = "codex",
        model: str = "gemma4:31b-cloud",
        provider: str = "ollama",
        timeout_seconds: int = 180,
        runner: Runner = subprocess.run,
    ) -> None:
        if timeout_seconds < 1 or timeout_seconds > 900:
            raise ValueError("timeout_seconds must be 1..900")
        self.command = command
        self.model = model
        self.provider = provider
        self.timeout_seconds = timeout_seconds
        self.runner = runner

    def build_command(self, *, prompt: str, workdir: Path, output_path: Path) -> list[str]:
        if not prompt.strip():
            raise ValueError("prompt is required")
        root = workdir.resolve()
        if not root.is_dir():
            raise ValueError(f"workdir does not exist: {root}")
        return [
            self.command,
            "exec",
            "--oss",
            "--local-provider",
            self.provider,
            "--model",
            self.model,
            "--ephemeral",
            "--ignore-user-config",
            "--disable",
            "hooks",
            "--sandbox",
            "read-only",
            "-C",
            str(root),
            "--output-last-message",
            str(output_path),
            prompt,
        ]

    def execute(
        self,
        *,
        prompt: str,
        workdir: str | Path,
        evidence_path: str | Path | None = None,
        env: Mapping[str, str] | None = None,
    ) -> CodexExecutionResult:
        root = Path(workdir).resolve()
        with tempfile.TemporaryDirectory(prefix="phase8-codex-") as tmp:
            output_path = Path(tmp) / "last-message.txt"
            codex_home = Path(tmp) / "codex-home"
            codex_home.mkdir(mode=0o700)
            command = self.build_command(prompt=prompt, workdir=root, output_path=output_path)
            run_env = dict(os.environ)
            run_env.update(env or {})
            run_env["CODEX_HOME"] = str(codex_home)
            started = time.monotonic()
            try:
                completed = self.runner(
                    command,
                    cwd=str(root),
                    env=run_env,
                    text=True,
                    capture_output=True,
                    timeout=self.timeout_seconds,
                    check=False,
                )
                timed_out = False
                returncode = completed.returncode
                stdout = completed.stdout or ""
                stderr = completed.stderr or ""
            except subprocess.TimeoutExpired as exc:
                timed_out = True
                returncode = 124
                stdout = exc.stdout or ""
                stderr = exc.stderr or ""
            elapsed_ms = int((time.monotonic() - started) * 1000)
            last_message = output_path.read_text(encoding="utf-8").strip() if output_path.exists() else ""
            result = CodexExecutionResult(
                ok=returncode == 0 and not timed_out,
                returncode=returncode,
                timed_out=timed_out,
                model=self.model,
                provider=self.provider,
                workdir=str(root),
                elapsed_ms=elapsed_ms,
                stdout=stdout,
                stderr=stderr,
                last_message=last_message,
            )
            if evidence_path is not None:
                target = Path(evidence_path)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(json.dumps(result.to_dict(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
            return result
