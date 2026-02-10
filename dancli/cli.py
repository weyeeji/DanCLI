"""简单的命令行版本用于测试"""

import asyncio
import os
import sys
from pathlib import Path

from dancli.config.manager import ConfigManager
from dancli.config.models import AppConfig, LLMConfig
from dancli.executor.runner import CommandRunner
from dancli.executor.safety import SafetyChecker
from dancli.learner.explorer import HelpExplorer
from dancli.learner.generator import SkillGenerator
from dancli.learner.validator import ToolValidator
from dancli.llm.prompts import PromptTemplate
from dancli.llm.service import LLMService
from dancli.skills.manager import SkillManager


class SimpleCLI:
    """简单命令行界面"""

    def __init__(self):
        self.config_manager = ConfigManager()
        self.config = None
        self.skill_manager = None
        self.llm_service = None
        self.executor = CommandRunner(SafetyChecker())

    def print_banner(self):
        """打印欢迎信息"""
        print("""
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
""")
        print("DanCLI 让命令行操作像聊天一样简单\n")

    async def run(self):
        """运行 CLI"""
        self.print_banner()

        # 检查配置
        if not self.config_manager.exists():
            print("⚠️  未检测到配置文件，进入配置向导...\n")
            await self.config_wizard()
        else:
            try:
                self.config = self.config_manager.load()
                self.skill_manager = SkillManager(self.config.skills_dir)
                self.llm_service = LLMService(self.config.llm)
                print(f"✅ LLM 配置有效 ({self.config.llm.model_name})\n")
                await self.show_skills()
            except Exception as e:
                print(f"❌ 加载配置失败: {e}\n")
                await self.config_wizard()

        # 主循环
        while True:
            try:
                text = input("DanCLI > ").strip()
                if not text:
                    continue

                if text.startswith("/"):
                    await self.handle_command(text)
                else:
                    await self.handle_natural_language(text)

            except KeyboardInterrupt:
                print("\n再见！")
                break
            except EOFError:
                print("\n再见！")
                break

    async def config_wizard(self):
        """配置向导"""
        print("🔧 配置向导\n")

        # 选择提供商
        print("步骤 1/4: 选择 LLM 提供商")
        print("   1. OpenAI (默认: https://api.openai.com/v1)")
        print("   2. Anthropic Claude (https://api.anthropic.com/v1)")
        print("   3. 自定义")
        choice = input("\n请输入选项 (1-3，默认 1): ").strip() or "1"

        providers = {
            "1": ("openai", "https://api.openai.com/v1", "gpt-4"),
            "2": ("anthropic", "https://api.anthropic.com/v1", "claude-3-sonnet-20240229"),
            "3": ("custom", None, None),
        }

        provider, base_url, default_model = providers.get(choice, providers["1"])

        if provider == "custom":
            print("\n步骤 2/4: 输入 API Base URL")
            base_url = input("API Base URL: ").strip()
            if not base_url:
                print("❌ API Base URL 不能为空")
                return
        else:
            print(f"\n已选择: {provider} ({base_url})")

        # 输入 API Key
        print("\n步骤 3/4: 输入 API Key")
        print("⚠️  API Key 将保存在 ~/.dancli/config.yaml")
        api_key = input("API Key: ").strip()
        if not api_key:
            print("❌ API Key 不能为空")
            return

        # 输入模型名称
        print("\n步骤 4/4: 输入模型名称")
        model = input(f"模型名称 (默认: {default_model}): ").strip() or default_model

        # 创建配置
        config = AppConfig(
            llm=LLMConfig(
                provider=provider,
                api_base_url=base_url,
                api_key=api_key,
                model_name=model,
            )
        )

        # 测试连接
        print("\n正在测试 LLM 连接...")
        success, msg = await self.config_manager.validate_connection(config)

        if success:
            self.config_manager.save(config)
            self.config = config
            self.skill_manager = SkillManager(config.skills_dir)
            self.llm_service = LLMService(config.llm)
            print(f"✅ 配置已保存到 ~/.dancli/config.yaml\n")
            await self.show_skills()
        else:
            print(f"❌ 连接测试失败: {msg}\n")

    async def show_skills(self):
        """显示已学习的技能"""
        if not self.skill_manager:
            return

        skills = self.skill_manager.list_skills()

        if skills:
            print(f"📚 已掌握 {len(skills)} 个工具:")
            for skill in skills:
                print(f"   • {skill.tool_name} ({skill.total_commands} 个命令)")
        else:
            print("💡 提示: 输入 /learn <tool> 学习新工具")

        print("\n快捷命令: /learn, /skills, /open, /config, /exit\n")

    async def handle_command(self, text: str):
        """处理内置命令"""
        parts = text.split()
        cmd = parts[0].lower()
        args = parts[1:]

        if cmd == "/exit":
            print("再见！")
            sys.exit(0)

        elif cmd == "/learn":
            if not args:
                print("用法: /learn <tool>")
                return
            await self.learn_tool(args[0])

        elif cmd == "/skills":
            await self.show_skills()

        elif cmd == "/open":
            if not args:
                print("用法: /open <tool>")
                return
            await self.open_skill(args[0])

        elif cmd == "/config":
            await self.config_wizard()

        else:
            print(f"未知命令: {cmd}")

    async def learn_tool(self, tool_name: str):
        """学习工具"""
        if not self.llm_service:
            print("❌ LLM 服务未配置")
            return

        print(f"\n🔍 开始学习 {tool_name}...")

        try:
            # 1. 检查工具可用性
            explorer = HelpExplorer(tool_name)
            version = await explorer.get_version()

            if version:
                print(f"✅ 检测到 {tool_name} 版本: {version}")
            else:
                print(f"⚠️  无法检测 {tool_name} 版本，继续尝试...")

            # 2. 探索 help 文档
            print("正在探索帮助文档...")
            help_docs = await explorer.explore()
            print(f"✅ 发现 {len(help_docs)} 个命令")

            # 3. 生成技能文件
            print("正在生成技能文件...")
            generator = SkillGenerator(self.llm_service)
            skill = await generator.generate(tool_name, version, help_docs)

            # 4. 保存技能
            if self.skill_manager:
                self.skill_manager.save_skill(skill)
                print(f"✅ 技能文件已保存: {tool_name}.md")

            # 5. 验证测试
            print("正在验证学习成果...")
            validator = ToolValidator(tool_name)
            result = await validator.run_basic_tests()

            if result.success:
                print(f"✅ {tool_name} 学习完成并已验证可用！\n")
            else:
                print(f"⚠️  学习完成但验证未通过: {result.message}\n")

        except Exception as e:
            print(f"❌ 学习失败: {e}\n")

    async def open_skill(self, tool_name: str):
        """打开技能文件"""
        if not self.skill_manager:
            print("❌ 技能管理器未初始化")
            return

        skill = self.skill_manager.get_skill(tool_name)
        if not skill:
            print(f"❌ 未找到 {tool_name} 的技能文件")
            return

        print(f"\n📄 {tool_name} 技能文件:\n")
        print(skill.markdown_content[:3000])
        if len(skill.markdown_content) > 3000:
            print("\n... (内容已截断)")
        print()

    async def handle_natural_language(self, text: str):
        """处理自然语言输入"""
        if not self.llm_service or not self.skill_manager:
            print("❌ 服务未初始化，请先运行 /config")
            return

        # 检测涉及的工具
        text_lower = text.lower()
        skills = self.skill_manager.list_skills()
        tool_name = None

        for skill in skills:
            if skill.tool_name.lower() in text_lower:
                tool_name = skill.tool_name
                break

        if not tool_name:
            if "git" in text_lower:
                tool_name = "git"
            elif "docker" in text_lower:
                tool_name = "docker"

        if not tool_name:
            print("无法确定要使用的工具。已学习的工具:")
            for skill in skills:
                print(f"   • {skill.tool_name}")
            print("请先学习相关工具: /learn <tool>")
            return

        if not self.skill_manager.skill_exists(tool_name):
            print(f"⚠️  尚未学习 {tool_name}，请先运行 /learn {tool_name}")
            return

        # 获取相关技能内容
        skill = self.skill_manager.get_skill(tool_name)
        if not skill:
            print(f"❌ 无法加载 {tool_name} 技能")
            return

        relevant = self.skill_manager.search_relevant(text, tool_name)

        # 生成命令
        print("正在分析需求...")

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
            print("\n根据您的需求，建议执行以下命令:\n")

            # 提取命令
            import re
            code_blocks = re.findall(r"```bash\n(.*?)\n```", response, re.DOTALL)
            if code_blocks:
                commands = code_blocks[0].strip().split("\n")
                for cmd in commands:
                    cmd = cmd.strip()
                    if cmd and not cmd.startswith("#"):
                        print(f"  $ {cmd}")

                        # 安全检查
                        safety = self.executor.check_safety(cmd)
                        if safety.is_dangerous:
                            print(f"  ⚠️  危险操作: {safety.reason}")
                        elif safety.requires_confirmation:
                            print(f"  ℹ️  需要确认: {safety.reason}")

            print("\n请确认是否执行这些命令 (功能待完善)\n")

        except Exception as e:
            print(f"❌ 生成命令失败: {e}\n")


def main():
    """主函数"""
    cli = SimpleCLI()
    asyncio.run(cli.run())


if __name__ == "__main__":
    main()
