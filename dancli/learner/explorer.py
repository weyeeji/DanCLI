"""Help 文档探索器"""

import asyncio
import re
import subprocess
from dataclasses import dataclass
from typing import Optional


@dataclass
class CommandInfo:
    """命令信息"""

    name: str
    description: str
    help_text: str


class HelpExplorer:
    """Help 文档探索器"""

    def __init__(self, tool_name: str):
        self.tool_name = tool_name
        self.discovered_commands: dict[str, CommandInfo] = {}
        self._max_commands = 50  # 防止无限递归

    async def explore(self) -> dict[str, str]:
        """递归探索所有子命令的 help 文档"""
        help_docs = {}

        # 1. 获取主 help
        main_help = await self._get_help([])
        if not main_help:
            raise RuntimeError(f"无法获取 {self.tool_name} 的帮助文档")

        help_docs["main"] = main_help

        # 2. 解析子命令列表
        subcommands = self._parse_subcommands(main_help)

        # 3. 获取每个子命令的 help
        for subcmd in subcommands[: self._max_commands]:
            try:
                help_text = await self._get_help([subcmd])
                if help_text:
                    help_docs[subcmd] = help_text
            except Exception:
                continue

        return help_docs

    async def _get_help(self, args: list[str]) -> str:
        """获取帮助文档"""
        commands = [self.tool_name] + args + ["--help"]

        try:
            proc = await asyncio.create_subprocess_exec(
                *commands,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(
                proc.communicate(), timeout=10
            )

            # 有些工具将 help 输出到 stderr
            output = stdout.decode("utf-8", errors="ignore")
            if not output.strip():
                output = stderr.decode("utf-8", errors="ignore")

            return output
        except asyncio.TimeoutError:
            return ""
        except Exception:
            return ""

    def _parse_subcommands(self, help_text: str) -> list[str]:
        """解析子命令列表"""
        subcommands = []

        # 常见模式匹配
        patterns = [
            # git 风格: "   add        Add file contents"
            r"^\s{2,}([a-z][-a-z0-9]*)\s{2,}",
            # docker 风格: "  add         Add file contents"
            r"^\s+([a-z][-a-z0-9]*)\s+",
            # 标题风格: "COMMANDS
            #   init      Initialize"
            r"^\s{2,}([a-z][-a-z0-9]*)\s*[-:]?\s*",
        ]

        lines = help_text.split("\n")
        in_commands_section = False

        for i, line in enumerate(lines):
            # 检测命令章节
            if re.match(
                r"^(COMMANDS|SUBCOMMANDS|AVAILABLE COMMANDS|COMMAND)",
                line.strip(),
                re.IGNORECASE,
            ):
                in_commands_section = True
                continue

            # 检测章节结束
            if in_commands_section and line.strip() and not line.startswith(" "):
                if re.match(r"^[A-Z][A-Z\s]+$", line.strip()):
                    in_commands_section = False

            # 提取子命令
            for pattern in patterns:
                match = re.match(pattern, line)
                if match:
                    cmd = match.group(1)
                    # 过滤常见非命令词
                    if cmd not in ["usage", "options", "arguments", "example", "see", "for"]:
                        subcommands.append(cmd)
                    break

        # 去重并保持顺序
        seen = set()
        unique_cmds = []
        for cmd in subcommands:
            if cmd not in seen and len(cmd) > 1:
                seen.add(cmd)
                unique_cmds.append(cmd)

        return unique_cmds

    async def get_version(self) -> Optional[str]:
        """获取工具版本"""
        version_flags = ["--version", "-v", "-V", "version"]

        for flag in version_flags:
            try:
                proc = await asyncio.create_subprocess_exec(
                    self.tool_name,
                    flag,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )
                stdout, stderr = await asyncio.wait_for(
                    proc.communicate(), timeout=5
                )

                output = stdout.decode("utf-8", errors="ignore")
                if not output.strip():
                    output = stderr.decode("utf-8", errors="ignore")

                if output.strip():
                    # 提取版本号
                    version_match = re.search(
                        r"(\d+\.\d+(?:\.\d+)?)", output.strip().split("\n")[0]
                    )
                    if version_match:
                        return version_match.group(1)
                    return output.strip().split("\n")[0][:50]
            except Exception:
                continue

        return None
