"""
示例：将 DanCLI 集成到你自己的 CLI 工具中

假设你有一个名为 "mytool" 的 CLI 工具，你想让用户可以用自然语言使用它。
"""

import asyncio
import sys
from pathlib import Path

# 确保 DanCLI 在路径中（实际使用时应该已安装）
sys.path.insert(0, str(Path(__file__).parent.parent))

from dancli.config.manager import ConfigManager
from dancli.config.models import AppConfig, LLMConfig
from dancli.llm.service import LLMService
from dancli.llm.prompts import PromptTemplate
from dancli.skills.manager import SkillManager
from dancli.learner.explorer import HelpExplorer
from dancli.learner.generator import SkillGenerator
from dancli.executor.runner import CommandRunner
from dancli.executor.safety import SafetyChecker
import json
import re


class NaturalLanguageCLI:
    """自然语言 CLI 包装器"""

    def __init__(self, tool_name: str):
        self.tool_name = tool_name
        self.config = self._load_config()
        self.llm = LLMService(self.config.llm)
        self.skills = SkillManager(self.config.skills_dir)
        self.executor = CommandRunner(SafetyChecker())

    def _load_config(self) -> AppConfig:
        """加载或创建配置"""
        manager = ConfigManager()

        if manager.exists():
            return manager.load()

        # 创建默认配置
        print("首次使用，需要配置 LLM API")
        print("-" * 50)

        api_key = input("请输入 API Key: ").strip()
        api_base = input("请输入 API Base URL (默认: https://api.openai.com/v1): ").strip()
        model = input("请输入模型名称 (默认: gpt-4): ").strip()

        config = AppConfig(
            llm=LLMConfig(
                provider="openai",
                api_base_url=api_base or "https://api.openai.com/v1",
                api_key=api_key,
                model_name=model or "gpt-4",
                timeout=120,  # 增加超时时间
            )
        )

        manager.save(config)
        print(f"✅ 配置已保存到: {manager.config_path}")
        return config

    async def ensure_learned(self) -> bool:
        """确保工具已被学习"""
        if self.skills.skill_exists(self.tool_name):
            return True

        print(f"🔍 首次使用，正在学习 {self.tool_name}...")
        print("   这可能需要几分钟时间...")

        try:
            # 1. 探索帮助文档
            explorer = HelpExplorer(self.tool_name)
            version = await explorer.get_version()
            print(f"   检测到版本: {version or 'unknown'}")

            help_docs = await explorer.explore()
            print(f"   发现 {len(help_docs)} 个命令")

            # 2. 生成技能文件
            generator = SkillGenerator(self.llm)
            skill = await generator.generate(self.tool_name, version, help_docs)

            # 3. 保存技能
            self.skills.save_skill(skill)
            print(f"✅ {self.tool_name} 学习完成！")
            return True

        except Exception as e:
            print(f"❌ 学习失败: {e}")
            return False

    async def generate_command(self, user_input: str) -> dict:
        """根据用户输入生成命令"""
        # 获取相关技能内容
        relevant = self.skills.search_relevant(user_input, self.tool_name)

        # 构建 prompt
        prompt = PromptTemplate.COMMAND_GENERATION_PROMPT.format(
            user_input=user_input,
            skill_content=relevant,
            cwd=str(Path.cwd()),
            learned_tools=self.tool_name,
            target_tool=self.tool_name,
        )

        messages = [
            {"role": "system", "content": PromptTemplate.SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ]

        # 调用 LLM
        response = await self.llm.chat(messages, max_tokens=2000)

        # 解析 JSON 响应
        try:
            # 尝试提取 JSON 代码块
            json_match = re.search(r'```json\n(.*?)\n```', response, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                json_str = response

            return json.loads(json_str)
        except json.JSONDecodeError:
            # 如果不是 JSON，返回原始响应
            return {
                "analysis": "无法解析为结构化数据",
                "raw_response": response,
                "steps": [],
                "confidence": "low"
            }

    async def run_interactive(self):
        """运行交互模式"""
        print(f"\n{'='*60}")
        print(f"🚀 {self.tool_name} 自然语言助手")
        print(f"{'='*60}")
        print(f"输入自然语言描述，我会帮你生成 {self.tool_name} 命令")
        print("输入 'exit' 或 'quit' 退出\n")

        # 确保已学习
        if not await self.ensure_learned():
            print("无法继续，学习失败")
            return

        # 显示已学习的技能信息
        skill = self.skills.get_skill(self.tool_name)
        print(f"📚 已学习 {skill.metadata.total_commands} 个命令\n")

        # 交互循环
        while True:
            try:
                user_input = input(f"{self.tool_name}> ").strip()

                if not user_input:
                    continue

                if user_input.lower() in ['exit', 'quit', 'q']:
                    print("再见！")
                    break

                # 生成命令
                print("\n🤖 正在思考...")
                result = await self.generate_command(user_input)

                # 显示分析
                print(f"\n📊 分析: {result.get('analysis', 'N/A')}")
                print(f"🎯 置信度: {result.get('confidence', 'N/A')}")

                # 显示生成的命令
                steps = result.get('steps', [])
                if steps:
                    print(f"\n💻 建议的命令:")
                    for i, step in enumerate(steps, 1):
                        cmd = step.get('command', '')
                        desc = step.get('description', '')
                        is_dangerous = step.get('is_dangerous', False)

                        print(f"\n   {i}. {desc}")
                        print(f"      $ {cmd}")

                        if is_dangerous:
                            danger_reason = step.get('danger_reason', '危险操作')
                            print(f"      ⚠️  警告: {danger_reason}")

                    # 询问是否执行
                    print()
                    confirm = input("是否执行这些命令? (y/n): ").strip().lower()

                    if confirm == 'y':
                        for step in steps:
                            cmd = step.get('command', '')
                            if cmd:
                                print(f"\n$ {cmd}")
                                # 这里可以实际执行命令
                                # result = await self.executor.execute(cmd)
                                print("(执行功能已禁用，请手动复制执行)")

                # 显示需要澄清的问题
                questions = result.get('questions', [])
                if questions:
                    print(f"\n❓ 需要更多信息:")
                    for q in questions:
                        print(f"   - {q}")

                print()

            except KeyboardInterrupt:
                print("\n再见！")
                break
            except Exception as e:
                print(f"\n❌ 错误: {e}\n")


async def main():
    """主函数"""
    # 使用示例：包装 git 工具
    cli = NaturalLanguageCLI("git")
    await cli.run_interactive()


if __name__ == "__main__":
    asyncio.run(main())
