"""安全检查器"""

import re
from dataclasses import dataclass
from typing import Optional


@dataclass
class SafetyResult:
    """安全检查结果"""

    is_safe: bool
    is_dangerous: bool
    requires_confirmation: bool
    reason: str
    risk_level: str  # "low", "medium", "high", "critical"


class SafetyChecker:
    """安全检查器"""

    # 危险命令模式
    DANGEROUS_PATTERNS = [
        # 系统级危险
        (r"rm\s+-rf\s+/", "critical", "删除根目录"),
        (r"rm\s+-rf\s+/?\*", "critical", "删除所有文件"),
        (r">\s+/dev/(sd|hd|disk)", "critical", "直接写入磁盘"),
        (r"dd\s+if=.*of=/dev/", "critical", "dd 写入设备"),
        (r":\(\)\{\s*:\|\:\&\s*\};:", "critical", "fork 炸弹"),
        (r"mv\s+/\s+", "critical", "移动根目录"),
        (r"mkfs\.\w+\s+/dev/", "critical", "格式化磁盘设备"),

        # Git 危险操作
        (r"git\s+push\s+.*--force(?!-with-lease)", "high", "强制推送（非 lease 模式）"),
        (r"git\s+reset\s+--hard", "high", "硬重置（可能丢失工作）"),
        (r"git\s+clean\s+-fd", "high", "强制清理未跟踪文件"),
        (r"git\s+branch\s+-D", "medium", "强制删除分支"),
        (r"git\s+rebase\s+.*--interactive", "medium", "交互式变基（可能复杂）"),

        # 文件操作
        (r">\s*/etc/", "high", "覆盖系统配置文件"),
        (r"chmod\s+-R\s+777\s+/", "critical", "递归修改根目录权限"),
        (r"chown\s+-R", "high", "递归修改所有者"),

        # 网络危险
        (r"curl\s+.*\|\s*sh", "high", "管道执行远程脚本"),
        (r"wget\s+.*\|\s*sh", "high", "管道执行远程脚本"),
        (r"curl\s+.*\|\s*bash", "high", "管道执行远程脚本"),

        # 数据库危险
        (r"DROP\s+DATABASE", "critical", "删除数据库"),
        (r"DROP\s+TABLE", "high", "删除表"),
    ]

    # 需要确认的模式
    CONFIRM_PATTERNS = [
        (r"rm\s+-[rf]+", "删除文件/目录"),
        (r"docker\s+(rm|stop|kill)", "Docker 容器操作"),
        (r"kubectl\s+delete", "K8s 删除资源"),
        (r"git\s+push", "推送到远程"),
        (r"git\s+merge", "合并分支"),
        (r"git\s+rebase", "变基操作"),
    ]

    def check(self, command: str) -> SafetyResult:
        """检查命令安全性"""
        command_lower = command.lower().strip()

        # 检查危险模式
        for pattern, risk_level, reason in self.DANGEROUS_PATTERNS:
            if re.search(pattern, command_lower):
                return SafetyResult(
                    is_safe=False,
                    is_dangerous=True,
                    requires_confirmation=True,
                    reason=reason,
                    risk_level=risk_level,
                )

        # 检查需要确认的模式
        for pattern, reason in self.CONFIRM_PATTERNS:
            if re.search(pattern, command_lower):
                return SafetyResult(
                    is_safe=True,
                    is_dangerous=False,
                    requires_confirmation=True,
                    reason=reason,
                    risk_level="medium",
                )

        return SafetyResult(
            is_safe=True,
            is_dangerous=False,
            requires_confirmation=False,
            reason="",
            risk_level="low",
        )

    def requires_confirmation(self, command: str) -> bool:
        """快速检查是否需要确认"""
        result = self.check(command)
        return result.requires_confirmation
