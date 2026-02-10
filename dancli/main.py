"""DanCLI 主入口"""

import asyncio
import sys
from pathlib import Path


def main():
    """主函数"""
    # 检查 Python 版本
    if sys.version_info < (3, 10):
        print("错误: DanCLI 需要 Python 3.10 或更高版本")
        sys.exit(1)

    # 导入并运行 TUI
    from dancli.tui import DanCLIApp

    app = DanCLIApp()
    app.run()


if __name__ == "__main__":
    main()
