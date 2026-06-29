import subprocess
from dataclasses import dataclass

from loguru import logger

from app.core.config import settings


@dataclass
class KubectlResult:
    command: list[str]
    success: bool
    stdout: str
    stderr: str
    return_code: int

    def to_dict(self) -> dict[str, object]:
        return {
            "command": " ".join(self.command),
            "success": self.success,
            "stdout": self.stdout,
            "stderr": self.stderr,
            "return_code": self.return_code,
        }


class KubectlExecutor:
    def __init__(self, timeout_seconds: int = 20) -> None:
        self.timeout_seconds = timeout_seconds

    def run(self, args: list[str]) -> KubectlResult:
        command = self._build_command(args)
        logger.info("Running kubectl command: {}", " ".join(command))

        try:
            completed = subprocess.run(
                command,
                capture_output=True,
                check=False,
                text=True,
                timeout=self.timeout_seconds,
            )
        except FileNotFoundError:
            logger.error("kubectl was not found on PATH")
            return KubectlResult(
                command=command,
                success=False,
                stdout="",
                stderr="kubectl was not found on PATH",
                return_code=127,
            )
        except subprocess.TimeoutExpired as error:
            logger.error("kubectl command timed out: {}", " ".join(command))
            return KubectlResult(
                command=command,
                success=False,
                stdout=error.stdout or "",
                stderr=f"Command timed out after {self.timeout_seconds} seconds",
                return_code=124,
            )

        success = completed.returncode == 0
        if not success:
            logger.warning(
                "kubectl command failed with code {}: {}",
                completed.returncode,
                completed.stderr.strip(),
            )

        return KubectlResult(
            command=command,
            success=success,
            stdout=completed.stdout,
            stderr=completed.stderr,
            return_code=completed.returncode,
        )

    def _build_command(self, args: list[str]) -> list[str]:
        command = ["kubectl", *args]
        if settings.kubeconfig_path:
            command.extend(["--kubeconfig", settings.kubeconfig_path])
        return command
