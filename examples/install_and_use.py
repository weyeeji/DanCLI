"""
DanCLI 安装和使用示例

这个示例展示了如何在新环境中安装和使用 DanCLI
"""

print("""
╔══════════════════════════════════════════════════════════════════╗
║                    DanCLI 安装和使用指南                          ║
╚══════════════════════════════════════════════════════════════════╝

📦 安装方式
═══════════════════════════════════════════════════════════════════

方式 1: 从源码安装（推荐开发使用）
───────────────────────────────────────────────────────────────────
    git clone <your-repo-url> DanCLI
    cd DanCLI
    pip install poetry
    poetry install

方式 2: 使用 pip 安装
───────────────────────────────────────────────────────────────────
    pip install git+<your-repo-url>

方式 3: 作为依赖添加到你的项目
───────────────────────────────────────────────────────────────────
    # 在你的 pyproject.toml 中添加
    [tool.poetry.dependencies]
    dancli = {git = "<your-repo-url>"}

    # 或使用 pip
    pip install git+<your-repo-url>


⚙️  配置 API
═══════════════════════════════════════════════════════════════════

方式 1: 使用环境变量
───────────────────────────────────────────────────────────────────
    export DANCLI_API_KEY="sk-your-api-key"
    export DANCLI_API_BASE="https://api.openai.com/v1"
    export DANCLI_MODEL="gpt-4"

方式 2: 首次运行向导
───────────────────────────────────────────────────────────────────
    dancli
    # 或
    python -m dancli.main
    # 程序会引导你完成配置

方式 3: 手动创建配置文件
───────────────────────────────────────────────────────────────────
    # Linux/macOS: ~/.dancli/config.yaml
    # Windows: %USERPROFILE%\.dancli\config.yaml

    内容示例:
    ───────────────────────────────────────────────────────────────
    llm:
      provider: openai
      api_base_url: https://api.openai.com/v1
      api_key: sk-your-api-key
      model_name: gpt-4
      temperature: 0.3
      timeout: 120
      max_tokens: 4096


🚀 使用 DanCLI
═══════════════════════════════════════════════════════════════════

启动 TUI 界面
───────────────────────────────────────────────────────────────────
    dancli
    # 或
    python -m dancli.main

启动简单 CLI 界面
───────────────────────────────────────────────────────────────────
    python -m dancli.cli


📚 在你的项目中使用 DanCLI
═══════════════════════════════════════════════════════════════════

示例 1: 学习一个 CLI 工具
───────────────────────────────────────────────────────────────────
    import asyncio
    from dancli.config.models import AppConfig, LLMConfig
    from dancli.llm.service import LLMService
    from dancli.learner.explorer import HelpExplorer
    from dancli.learner.generator import SkillGenerator
    from dancli.skills.manager import SkillManager

    async def learn_tool():
        # 配置
        config = AppConfig(
            llm=LLMConfig(
                provider="openai",
                api_base_url="https://api.openai.com/v1",
                api_key="sk-your-api-key",
                model_name="gpt-4",
            )
        )

        # 初始化
        llm = LLMService(config.llm)
        skills = SkillManager(config.skills_dir)

        # 学习
        explorer = HelpExplorer("your-tool")
        help_docs = await explorer.explore()

        generator = SkillGenerator(llm)
        skill = await generator.generate("your-tool", "1.0.0", help_docs)

        skills.save_skill(skill)
        print(f"已学习: {skill.metadata.tool_name}")

    asyncio.run(learn_tool())

示例 2: 生成命令
───────────────────────────────────────────────────────────────────
    from dancli.llm.prompts import PromptTemplate
    from dancli.skills.manager import SkillManager

    async def generate_command(user_input: str):
        skills = SkillManager("~/.dancli/skills")

        # 搜索相关内容
        relevant = skills.search_relevant(user_input, "your-tool")

        # 构建 prompt
        prompt = PromptTemplate.COMMAND_GENERATION_PROMPT.format(
            user_input=user_input,
            skill_content=relevant,
            cwd="/current/dir",
            learned_tools="your-tool",
            target_tool="your-tool",
        )

        # 调用 LLM 生成命令
        messages = [
            {"role": "system", "content": PromptTemplate.SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ]

        response = await llm_service.chat(messages)
        return response


📁 项目结构说明
═══════════════════════════════════════════════════════════════════

安装后，DanCLI 会在你的主目录下创建以下结构:

    ~/.dancli/
    ├── config.yaml          # 配置文件
    ├── history.json         # 历史记录
    └── skills/              # 学习的技能文件
        ├── git.md           # git 技能文档
        ├── git.meta.json    # git 元数据
        ├── docker.md        # docker 技能文档
        └── ...


🔧 常见问题
═══════════════════════════════════════════════════════════════════

Q: 安装后找不到 dancli 命令?
A: 确保你的 Python 脚本目录在 PATH 中，或使用 python -m dancli.main

Q: API 连接超时?
A: 在配置中增加 timeout 值，或使用更快的网络连接

Q: 如何更新已学习的技能?
A: 删除 ~/.dancli/skills/<tool>.md 和 .meta.json，然后重新学习

Q: 支持哪些 LLM?
A: 任何 OpenAI API 兼容的服务，包括 OpenAI、Azure OpenAI、
   本地模型（通过兼容层）等


📖 更多信息
═══════════════════════════════════════════════════════════════════

- 完整文档: README.md
- 示例代码: examples/
- 测试脚本: test_*.py

""")
