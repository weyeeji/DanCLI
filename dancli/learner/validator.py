"""工具验证器"""

import os
import tempfile
from dataclasses import dataclass
from pathlib import Path

import asyncio


@dataclass
class ValidationResult:
    """验证结果"""

    success: bool
    message: str
    details: list[tuple[str, str, bool, str]]  # (test_name, command, passed, output)


class ToolValidator:
    """工具验证器"""

    def __init__(self, tool_name: str):
        self.tool_name = tool_name

    async def run_basic_tests(self) -> ValidationResult:
        """运行基本验证测试"""
        details = []

        if self.tool_name == "git":
            return await self._validate_git()
        elif self.tool_name == "docker":
            return await self._validate_docker()
        else:
            # 通用验证：检查版本
            return await self._validate_generic()

    async def _validate_git(self) -> ValidationResult:
        """验证 git"""
        details = []
        temp_dir = None

        try:
            # 测试 1: 检查版本
            proc = await asyncio.create_subprocess_exec(
                "git", "--version",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, _ = await proc.communicate()
            version_output = stdout.decode().strip()
            details.append(("检查版本", "git --version", True, version_output))

            # 测试 2-5: 创建临时仓库并测试
            temp_dir = tempfile.mkdtemp(prefix="dancli-test-")
            cwd = temp_dir

            # 初始化仓库
            proc = await asyncio.create_subprocess_exec(
                "git", "init",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=cwd,
            )
            stdout, _ = await proc.communicate()
            details.append(("初始化仓库", "git init", True, stdout.decode().strip()))

            # 配置用户
            await asyncio.create_subprocess_exec(
                "git", "config", "user.email", "test@dancli.local",
                cwd=cwd,
            )
            await asyncio.create_subprocess_exec(
                "git", "config", "user.name", "DanCLI Test",
                cwd=cwd,
            )

            # 创建测试文件
            test_file = Path(cwd) / "test.txt"
            test_file.write_text("test content")

            # 添加文件
            proc = await asyncio.create_subprocess_exec(
                "git", "add", "test.txt",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=cwd,
            )
            await proc.communicate()
            details.append(("添加文件", "git add test.txt", True, ""))

            # 提交
            proc = await asyncio.create_subprocess_exec(
                "git", "commit", "-m", "test commit",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=cwd,
            )
            stdout, _ = await proc.communicate()
            details.append(("创建提交", "git commit -m 'test commit'", True, stdout.decode().strip()))

            # 检查日志
            proc = await asyncio.create_subprocess_exec(
                "git", "log", "--oneline",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=cwd,
            )
            stdout, _ = await proc.communicate()
            log_output = stdout.decode().strip()
            has_commit = "test commit" in log_output
            details.append(("验证提交", "git log --oneline", has_commit, log_output))

            success = all(d[2] for d in details)
            return ValidationResult(
                success=success,
                message="git 验证通过" if success else "git 验证失败",
                details=details,
            )

        except Exception as e:
            return ValidationResult(
                success=False,
                message=f"验证过程出错: {e}",
                details=details,
            )
        finally:
            if temp_dir:
                import shutil
                try:
                    shutil.rmtree(temp_dir)
                except Exception:
                    pass

    async def _validate_docker(self) -> ValidationResult:
        """验证 docker"""
        details = []

        try:
            # 检查版本
            proc = await asyncio.create_subprocess_exec(
                "docker", "--version",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, _ = await proc.communicate()
            version_output = stdout.decode().strip()
            details.append(("检查版本", "docker --version", True, version_output))

            # 检查守护进程
            proc = await asyncio.create_subprocess_exec(
                "docker", "info",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await proc.communicate()
            daemon_running = proc.returncode == 0
            details.append(("检查守护进程", "docker info", daemon_running, stdout.decode().strip()[:100]))

            success = all(d[2] for d in details)
            return ValidationResult(
                success=success,
                message="docker 验证通过" if success else "docker 验证失败",
                details=details,
            )

        except Exception as e:
            return ValidationResult(
                success=False,
                message=f"验证过程出错: {e}",
                details=details,
            )

    async def _validate_generic(self) -> ValidationResult:
        """通用验证"""
        details = []

        try:
            # 检查版本
            proc = await asyncio.create_subprocess_exec(
                self.tool_name, "--version",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await proc.communicate()

            if proc.returncode == 0:
                output = stdout.decode().strip() or stderr.decode().strip()
                details.append(("检查版本", f"{self.tool_name} --version", True, output[:200]))
            else:
                details.append(("检查版本", f"{self.tool_name} --version", False, stderr.decode().strip()))

            success = all(d[2] for d in details)
            return ValidationResult(
                success=success,
                message=f"{self.tool_name} 验证通过" if success else f"{self.tool_name} 验证失败",
                details=details,
            )

        except Exception as e:
            return ValidationResult(
                success=False,
                message=f"验证过程出错: {e}",
                details=details,
            )
