"""DanCLI TUI 应用"""

import asyncio
from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.reactive import reactive
from textual.widgets import (
    Button,
    Header,
    Input,
    Label,
    RichLog,
    Static,
)

from ..config.manager import ConfigManager
from ..config.models import AppConfig, LLMConfig
from ..executor.runner import CommandRunner
from ..executor.safety import SafetyChecker
from ..learner.explorer import HelpExplorer
from ..learner.generator import SkillGenerator
from ..learner.validator import ToolValidator
from ..llm.prompts import PromptTemplate
from ..llm.service import LLMService
from ..skills.manager import SkillManager


class StatusBar(Static):
    """状态栏"""

    status = reactive("就绪")

    def compose(self) -> ComposeResult:
        yield Label("就绪", id="status-text")

    def watch_status(self, status: str) -> None:
        try:
            label = self.query_one("#status-text", Label)
            label.update(status)
        except Exception:
            pass


class MessageLog(RichLog):
    """消息日志"""

    def __init__(self, id: str | None = None):
        super().__init__(highlight=True, markup=True, id=id)
        self.console = Console()

    def add_user_message(self, text: str) -> None:
        """添加用户消息"""
        self.write(Text(f"你: {text}", style="bold cyan"))

    def add_assistant_message(self, text: str) -> None:
        """添加助手消息"""
        self.write(Text(f"DanCLI: {text}", style="bold green"))

    def add_system_message(self, text: str) -> None:
        """添加系统消息"""
        self.write(Text(f"[系统] {text}", style="dim"))

    def add_code_block(self, code: str, language: str = "bash") -> None:
        """添加代码块"""
        from rich.syntax import Syntax

        syntax = Syntax(code, language, theme="monokai", line_numbers=True)
        self.write(syntax)

    def add_error(self, text: str) -> None:
        """添加错误消息"""
        self.write(Text(f"❌ {text}", style="bold red"))

    def add_success(self, text: str) -> None:
        """添加成功消息"""
        self.write(Text(f"✅ {text}", style="bold green"))

    def add_warning(self, text: str) -> None:
        """添加警告消息"""
        self.write(Text(f"⚠️ {text}", style="bold yellow"))

    def add_info(self, text: str) -> None:
        """添加信息消息"""
        self.write(Text(f"ℹ️ {text}", style="blue"))


class DanCLIApp(App):
    """DanCLI TUI 应用"""

    CSS = """
    Screen {
        align: center middle;
    }

    #main-container {
        width: 100%;
        height: 100%;
        padding: 1;
    }

    #message-log {
        width: 100%;
        height: 85%;
        border: solid green;
        padding: 1;
    }

    #input-container {
        width: 100%;
        height: auto;
        margin-top: 1;
    }

    #input-field {
        width: 80%;
    }

    #send-button {
        width: 20%;
    }

    #status-bar {
        dock: bottom;
        height: 1;
        background: $surface-darken-1;
        color: $text;
        padding: 0 1;
    }

    .title {
        text-align: center;
        text-style: bold;
    }
    """

    BINDINGS = [
        ("ctrl+c", "quit", "退出"),
        ("ctrl+l", "clear", "清屏"),
    ]

    def __init__(self):
        super().__init__()
        self.config_manager = ConfigManager()
        self.config: Optional[AppConfig] = None
        self.skill_manager: Optional[SkillManager] = None
        self.llm_service: Optional[LLMService] = None
        self.executor = CommandRunner(SafetyChecker())
        self.console = Console()

        # 配置向导状态
        self._config_step = 0
        self._config_data = {}
        self._in_config_wizard = False

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Container(id="main-container"):
            yield MessageLog(id="message-log")
            with Horizontal(id="input-container"):
                yield Input(placeholder="输入命令或描述你想做的事情...", id="input-field")
                yield Button("发送", id="send-button", variant="primary")
        yield StatusBar(id="status-bar")

    async def on_mount(self) -> None:
        """应用挂载时"""
        await self.show_welcome()
        await self.check_config()

    async def show_welcome(self) -> None:
        """显示欢迎界面"""
        log = self.query_one("#message-log", MessageLog)

        # ASCII Art Banner
        banner = """
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║   ██████╗  █████╗ ███╗   ██╗ ██████╗██╗     ██╗                 ║
║   ██╔══██╗██╔══██╗████╗  ██║██╔════╝██║     ██║                 ║
║   ██║  ██║███████║██╔██╗ ██║██║     ██║     ██║                 ║
║   ██║  ██║██╔══██║██║╚██╗██║██║     ██║     ██║                 ║
║   ██████╔╝██║  ██║██║ ╚████║╚██████╗███████╗██║                 ║
║   ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═══╝ ╚═════╝╚══════╝╚═╝                 ║
║                                                                  ║
║              对话式 CLI 助手 v1.0.0                              ║
╚══════════════════════════════════════════════════════════════════╝
"""
        log.write(banner)
        log.add_info("DanCLI 让命令行操作像聊天一样简单")
        log.write("")

    async def check_config(self) -> None:
        """检查配置"""
        log = self.query_one("#message-log", MessageLog)
        status = self.query_one("#status-bar", StatusBar)

        if not self.config_manager.exists():
            log.add_warning("未检测到配置文件，进入配置向导...")
            log.write("")
            await self.start_config_wizard()
        else:
            try:
                self.config = self.config_manager.load()
                self.skill_manager = SkillManager(self.config.skills_dir)
                self.llm_service = LLMService(self.config.llm)

                # 测试连接
                status.status = "正在测试 LLM 连接..."
                success, msg = await self.config_manager.validate_connection(self.config)

                if success:
                    log.add_success(f"LLM 配置有效 ({self.config.llm.model_name})")
                    status.status = f"就绪 | 模型: {self.config.llm.model_name}"
                    await self.show_skills()
                else:
                    log.add_error(f"LLM 连接失败: {msg}")
                    await self.start_config_wizard()
            except Exception as e:
                log.add_error(f"加载配置失败: {e}")
                await self.start_config_wizard()

    async def show_skills(self) -> None:
        """显示已学习的技能"""
        if not self.skill_manager:
            return

        log = self.query_one("#message-log", MessageLog)
        skills = self.skill_manager.list_skills()

        if skills:
            log.write("")
            log.add_info(f"📚 已掌握 {len(skills)} 个工具:")
            for skill in skills:
                log.write(f"   • {skill.tool_name} ({skill.total_commands} 个命令)")
        else:
            log.add_info("💡 提示: 输入 /learn <tool> 学习新工具")

        log.write("")
        log.add_info("快捷命令: /learn, /skills, /open, /config, /exit")
        log.write("")

    async def start_config_wizard(self) -> None:
        """开始配置向导"""
        log = self.query_one("#message-log", MessageLog)
        input_field = self.query_one("#input-field", Input)

        self._in_config_wizard = True
        self._config_step = 1
        self._config_data = {}

        log.add_info("🔧 配置向导")
        log.write("")
        log.add_info("步骤 1/4: 选择 LLM 提供商")
        log.write("   1. OpenAI (默认: https://api.openai.com/v1)")
        log.write("   2. Anthropic Claude (https://api.anthropic.com/v1)")
        log.write("   3. 自定义")
        log.write("")
        log.add_info("请输入选项 (1-3，默认 1):")
        input_field.placeholder = "选择提供商 (1-3): "
        input_field.focus()

    async def handle_config_wizard_input(self, text: str) -> None:
        """处理配置向导输入"""
        log = self.query_one("#message-log", MessageLog)
        input_field = self.query_one("#input-field", Input)
        status = self.query_one("#status-bar", StatusBar)

        if self._config_step == 1:
            # 选择提供商
            choice = text.strip() or "1"
            providers = {
                "1": ("openai", "https://api.openai.com/v1", "gpt-4"),
                "2": ("anthropic", "https://api.anthropic.com/v1", "claude-3-sonnet-20240229"),
                "3": ("custom", None, None),
            }

            provider, base_url, model = providers.get(choice, providers["1"])
            self._config_data["provider"] = provider
            self._config_data["base_url"] = base_url
            self._config_data["default_model"] = model

            if provider == "custom":
                self._config_step = 2
                log.add_info("步骤 2/4: 输入 API Base URL")
                log.add_info("示例: https://api.openai.com/v1")
                input_field.placeholder = "API Base URL: "
            else:
                log.add_info(f"已选择: {provider} ({base_url})")
                self._config_step = 3
                log.write("")
                log.add_info("步骤 3/4: 输入 API Key")
                log.add_warning("⚠️ API Key 将保存在 ~/.dancli/config.yaml")
                log.add_info("请确保您的环境安全")
                input_field.placeholder = "API Key: "
                input_field.password = True

        elif self._config_step == 2:
            # 自定义 API Base URL
            if not text.strip():
                log.add_error("API Base URL 不能为空")
                return

            self._config_data["base_url"] = text.strip()
            self._config_step = 3
            log.write("")
            log.add_info("步骤 3/4: 输入 API Key")
            log.add_warning("⚠️ API Key 将保存在 ~/.dancli/config.yaml")
            log.add_info("请确保您的环境安全")
            input_field.placeholder = "API Key: "
            input_field.password = True

        elif self._config_step == 3:
            # 输入 API Key
            if not text.strip():
                log.add_error("API Key 不能为空")
                return

            self._config_data["api_key"] = text.strip()
            self._config_step = 4
            log.write("")
            log.add_info("步骤 4/4: 输入模型名称")
            default_model = self._config_data.get("default_model", "gpt-4")
            log.add_info(f"默认: {default_model}")
            input_field.placeholder = f"模型名称 (默认: {default_model}): "
            input_field.password = False

        elif self._config_step == 4:
            # 输入模型名称
            model = text.strip() or self._config_data.get("default_model", "gpt-4")
            self._config_data["model"] = model

            # 创建配置
            config = AppConfig(
                llm=LLMConfig(
                    provider=self._config_data["provider"],
                    api_base_url=self._config_data["base_url"],
                    api_key=self._config_data["api_key"],
                    model_name=model,
                )
            )

            # 测试连接
            log.write("")
            status.status = "正在测试连接..."
            log.add_info("正在测试 LLM 连接...")

            success, msg = await self.config_manager.validate_connection(config)

            if success:
                self.config_manager.save(config)
                self.config = config
                self.skill_manager = SkillManager(config.skills_dir)
                self.llm_service = LLMService(config.llm)

                log.add_success("✅ 配置已保存到 ~/.dancli/config.yaml")
                log.add_info("配置信息已存储，请勿分享此文件")

                # 重置输入框
                input_field.placeholder = "输入命令或描述你想做的事情..."
                input_field.password = False

                status.status = f"就绪 | 模型: {config.llm.model_name}"
                self._in_config_wizard = False
                await self.show_skills()
            else:
                log.add_error(f"❌ 连接测试失败: {msg}")
                log.add_info("请检查 API Key 和网络连接")
                log.add_info("输入 /config 重新配置")

                # 重置输入框
                input_field.placeholder = "输入命令或描述你想做的事情..."
                input_field.password = False
                self._in_config_wizard = False

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        """处理输入提交"""
        text = event.value.strip()
        if not text:
            return

        if self._in_config_wizard:
            await self.handle_config_wizard_input(text)
            event.input.value = ""
            return

        await self.handle_input(text)
        event.input.value = ""

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        """处理按钮点击"""
        if event.button.id == "send-button":
            input_field = self.query_one("#input-field", Input)
            text = input_field.value.strip()
            if text:
                if self._in_config_wizard:
                    await self.handle_config_wizard_input(text)
                else:
                    await self.handle_input(text)
                input_field.value = ""

    async def handle_input(self, text: str) -> None:
        """处理用户输入"""
        if not text.strip():
            return

        log = self.query_one("#message-log", MessageLog)
        status = self.query_one("#status-bar", StatusBar)

        log.add_user_message(text)

        # 处理内置命令
        if text.startswith("/"):
            await self.handle_command(text)
            return

        # 处理自然语言输入
        if not self.llm_service:
            log.add_error("LLM 服务未配置，请先运行 /config")
            return

        await self.handle_natural_language(text)

    async def handle_command(self, text: str) -> None:
        """处理内置命令"""
        log = self.query_one("#message-log", MessageLog)
        status = self.query_one("#status-bar", StatusBar)

        parts = text.split()
        cmd = parts[0].lower()
        args = parts[1:]

        if cmd == "/exit":
            log.add_info("再见！")
            await asyncio.sleep(0.5)
            self.exit()

        elif cmd == "/learn":
            if not args:
                log.add_warning("用法: /learn <tool>")
                return
            await self.learn_tool(args[0])

        elif cmd == "/skills":
            await self.show_skills_list()

        elif cmd == "/open":
            if not args:
                log.add_warning("用法: /open <tool>")
                return
            await self.open_skill(args[0])

        elif cmd == "/config":
            await self.start_config_wizard()

        elif cmd == "/clear":
            log.clear()
            await self.show_welcome()

        else:
            log.add_warning(f"未知命令: {cmd}")

    async def learn_tool(self, tool_name: str) -> None:
        """学习工具"""
        log = self.query_one("#message-log", MessageLog)
        status = self.query_one("#status-bar", StatusBar)

        if not self.llm_service:
            log.add_error("LLM 服务未配置")
            return

        log.write("")
        log.add_info(f"🔍 开始学习 {tool_name}...")
        status.status = f"正在学习 {tool_name}..."

        try:
            # 1. 检查工具可用性
            explorer = HelpExplorer(tool_name)
            version = await explorer.get_version()

            if version:
                log.add_success(f"检测到 {tool_name} 版本: {version}")
            else:
                log.add_warning(f"无法检测 {tool_name} 版本，继续尝试...")

            # 2. 探索 help 文档
            log.add_info("正在探索帮助文档...")
            help_docs = await explorer.explore()
            log.add_success(f"发现 {len(help_docs)} 个命令")

            # 3. 生成技能文件
            log.add_info("正在生成技能文件...")
            generator = SkillGenerator(self.llm_service)
            skill = await generator.generate(tool_name, version, help_docs)

            # 4. 保存技能
            if self.skill_manager:
                self.skill_manager.save_skill(skill)
                log.add_success(f"技能文件已保存: {tool_name}.md")

            # 5. 验证测试
            log.add_info("正在验证学习成果...")
            validator = ToolValidator(tool_name)
            result = await validator.run_basic_tests()

            if result.success:
                log.add_success(f"✅ {tool_name} 学习完成并已验证可用！")
            else:
                log.add_warning(f"⚠️ 学习完成但验证未通过: {result.message}")
                for test_name, cmd, passed, output in result.details:
                    status_icon = "✅" if passed else "❌"
                    log.write(f"   {status_icon} {test_name}")

            status.status = "就绪"

        except Exception as e:
            log.add_error(f"学习失败: {e}")
            status.status = "就绪"

    async def show_skills_list(self) -> None:
        """显示技能列表"""
        log = self.query_one("#message-log", MessageLog)

        if not self.skill_manager:
            log.add_error("技能管理器未初始化")
            return

        skills = self.skill_manager.list_skills()

        if not skills:
            log.add_info("尚未学习任何工具")
            log.add_info("使用 /learn <tool> 开始学习")
            return

        log.write("")
        log.add_info(f"📚 已学习的工具 ({len(skills)}):")
        log.write("")
        log.write("┌──────────┬─────────┬─────────────────────┬────────────┐")
        log.write("│ 工具     │ 版本    │ 学习时间            │ 子命令数   │")
        log.write("├──────────┼─────────┼─────────────────────┼────────────┤")

        for skill in skills:
            time_str = skill.learned_at.strftime("%Y-%m-%d %H:%M")
            log.write(
                f"│ {skill.tool_name:<8} │ {str(skill.version or '-'):<7} │ {time_str} │ {skill.total_commands:<10} │"
            )

        log.write("└──────────┴─────────┴─────────────────────┴────────────┘")
        log.write("")

    async def open_skill(self, tool_name: str) -> None:
        """打开技能文件"""
        log = self.query_one("#message-log", MessageLog)

        if not self.skill_manager:
            log.add_error("技能管理器未初始化")
            return

        skill = self.skill_manager.get_skill(tool_name)
        if not skill:
            log.add_error(f"未找到 {tool_name} 的技能文件")
            return

        log.write("")
        log.add_info(f"📄 {tool_name} 技能文件:")
        log.write("")
        log.write(skill.markdown_content[:3000])
        if len(skill.markdown_content) > 3000:
            log.write("\n... (内容已截断)")

    async def handle_natural_language(self, text: str) -> None:
        """处理自然语言输入"""
        log = self.query_one("#message-log", MessageLog)

        if not self.llm_service or not self.skill_manager:
            log.add_error("服务未初始化")
            return

        # 意图识别（简化版）
        text_lower = text.lower()

        # 检测涉及的工具
        skills = self.skill_manager.list_skills()
        tool_name = None

        for skill in skills:
            if skill.tool_name.lower() in text_lower:
                tool_name = skill.tool_name
                break

        if not tool_name:
            # 尝试从文本推断
            if "git" in text_lower:
                tool_name = "git"
            elif "docker" in text_lower:
                tool_name = "docker"

        if not tool_name:
            log.add_info("无法确定要使用的工具。已学习的工具:")
            for skill in skills:
                log.write(f"   • {skill.tool_name}")
            log.add_info("请先学习相关工具: /learn <tool>")
            return

        # 检查是否已学习
        if not self.skill_manager.skill_exists(tool_name):
            log.add_warning(f"尚未学习 {tool_name}，请先运行 /learn {tool_name}")
            return

        # 获取相关技能内容
        skill = self.skill_manager.get_skill(tool_name)
        if not skill:
            log.add_error(f"无法加载 {tool_name} 技能")
            return

        relevant = self.skill_manager.search_relevant(text, tool_name)

        # 生成命令
        log.add_info("正在分析需求...")

        prompt = PromptTemplate.COMMAND_GENERATION_PROMPT.format(
            user_input=text,
            skill_content=relevant[:2000],
            cwd=str(Path.cwd()),
            learned_tools=", ".join([s.tool_name for s in skills]),
            target_tool=tool_name,
        )

        messages = [
            {"role": "system", "content": PromptTemplate.SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ]

        try:
            response = await self.llm_service.chat(messages, max_tokens=2000)

            # 解析响应（简化处理）
            log.write("")
            log.add_assistant_message("根据您的需求，建议执行以下命令:")
            log.write("")

            # 提取命令（简单实现）
            import re

            code_blocks = re.findall(r"```bash\n(.*?)\n```", response, re.DOTALL)
            if code_blocks:
                commands = code_blocks[0].strip().split("\n")
                for cmd in commands:
                    cmd = cmd.strip()
                    if cmd and not cmd.startswith("#"):
                        log.add_code_block(cmd)

                        # 安全检查
                        safety = self.executor.check_safety(cmd)
                        if safety.is_dangerous:
                            log.add_warning(f"⚠️ 危险操作: {safety.reason}")
                        elif safety.requires_confirmation:
                            log.add_info(f"ℹ️ 需要确认: {safety.reason}")

            log.write("")
            log.add_info("请确认是否执行这些命令 (功能待完善)")

        except Exception as e:
            log.add_error(f"生成命令失败: {e}")

    def action_clear(self) -> None:
        """清屏动作"""
        log = self.query_one("#message-log", MessageLog)
        log.clear()
        asyncio.create_task(self.show_welcome())
