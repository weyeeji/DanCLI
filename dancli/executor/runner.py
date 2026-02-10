"""命令执行器"""

import asyncio
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

from .safety import SafetyChecker, SafetyResult


@dataclass
class ExecutionResult:
    """执行结果"""

    command: str
    returncode: int
    stdout: str
    stderr: str
    success: bool


class CommandRunner:
    """命令执行器"""

    def __init__(self, safety_checker: Optional[SafetyChecker] = None):
        self.safety = safety_checker or SafetyChecker()

    async def execute(
        self,
        command: str,
        cwd: Optional[Path] = None,
        env: Optional[dict[str, str]] = None,
        stream_callback: Optional[Callable[[str], None]] = None,
        timeout: int = 60,
    ) -> ExecutionResult:
        """执行命令并实时输出"""

        # 使用 shell 执行
        proc = await asyncio.create_subprocess_shell(
            command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=cwd,
            env={**os.environ, **(env or {})},
        )

        stdout_chunks = []
        stderr_chunks = []

        # 读取输出
        async def read_stream(stream, chunks, callback_name):
            while True:
                line = await stream.readline()
                if not line:
                    break
                text = line.decode("utf-8", errors="replace")
                chunks.append(text)
                if stream_callback:
                    stream_callback(text)

        # 并发读取 stdout 和 stderr
        await asyncio.gather(
            read_stream(proc.stdout, stdout_chunks, "stdout"),
            read_stream(proc.stderr, stderr_chunks, "stderr"),
        )

        # 等待进程完成
        try:
            returncode = await asyncio.wait_for(proc.wait(), timeout=timeout)
        except asyncio.TimeoutError:
            proc.kill()
            return ExecutionResult(
                command=command,
                returncode=-1,
                stdout="".join(stdout_chunks),
                stderr="".join(stderr_chunks) + "\n[超时]",
                success=False,
            )

        stdout = "".join(stdout_chunks)
        stderr = "".join(stderr_chunks)

        return ExecutionResult(
            command=command,
            returncode=returncode,
            stdout=stdout,
            stderr=stderr,
            success=returncode == 0,
        )

    async def execute_script(
        self,
        commands: list[str],
        cwd: Optional[Path] = None,
        env: Optional[dict[str, str]] = None,
        stream_callback: Optional[Callable[[str], None]] = None,
        stop_on_error: bool = True,
    ) -> list[ExecutionResult]:
        """执行命令脚本"""
        results = []

        for cmd in commands:
            result = await self.execute(cmd, cwd, env, stream_callback)
            results.append(result)

            if stop_on_error and not result.success:
                break

        return results

    def check_safety(self, command: str) -> SafetyResult:
        """检查命令安全性"""
        return self.safety.check(command)
