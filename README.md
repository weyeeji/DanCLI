# DanCLI - 对话式 CLI 助手

DanCLI 是一个智能的命令行助手，能够自动学习 CLI 工具的帮助文档，生成结构化的技能文件，并将自然语言转换为可执行的 CLI 命令。

## ✨ 核心特性

- 🤖 **自动学习**: 自动探索 CLI 工具的 help 文档并生成结构化技能文件
- 📝 **Markdown 技能**: 生成详细的 Markdown 格式技能文档，包含命令详解、工作流示例
- 💬 **自然语言转命令**: 将自然语言描述转换为精确的 CLI 命令
- 🛡️ **安全检查**: 自动识别危险操作并给出警告
- 🎯 **上下文感知**: 基于已学习的技能文件生成命令，不编造参数

## 📦 安装

### 方式一：从源码安装（推荐开发使用）

```bash
# 克隆项目
git clone <your-repo-url> DanCLI
cd DanCLI

# 使用 Poetry 安装（推荐）
pip install poetry
poetry install

# 或者使用 pip
pip install -e .
```

### 方式二：作为依赖安装

```bash
pip install git+<your-repo-url>
```

### 依赖要求

- Python >= 3.10
- OpenAI 兼容的 API（支持自定义 API 地址和模型）

## 🚀 快速开始

### 1. 配置 API

首次运行时会自动进入配置向导：

```bash
dancli
# 或
python -m dancli.main
```

或者手动创建配置文件 `~/.dancli/config.yaml`：

```yaml
llm:
  provider: openai
  api_base_url: https://api.openai.com/v1
  api_key: sk-your-api-key
  model_name: gpt-4
  temperature: 0.3
  timeout: 120
  max_tokens: 4096
```

### 2. 学习 CLI 工具

```bash
# 学习 git
/learn git

# 学习 docker
/learn docker

# 学习 kubectl
/learn kubectl
```

### 3. 使用自然语言执行命令

```
DanCLI > 查看当前 git 状态
DanCLI > 创建一个叫 feature-login 的分支
DanCLI > 提交所有更改到 git
```

## 📚 作为库使用

DanCLI 可以作为 Python 库集成到你的项目中：

### 基础用法

```python
import asyncio
from dancli.config.models import AppConfig, LLMConfig
from dancli.llm.service import LLMService
from dancli.learner.explorer import HelpExplorer
from dancli.learner.generator import SkillGenerator
from dancli.skills.manager import SkillManager

async def learn_my_tool():
    # 1. 配置 LLM
    config = AppConfig(
        llm=LLMConfig(
            provider="openai",
            api_base_url="https://your-api.com/v1",
            api_key="your-api-key",
            model_name="gpt-4",
        )
    )

    # 2. 初始化服务
    llm_service = LLMService(config.llm)
    skill_manager = SkillManager(config.skills_dir)

    # 3. 探索工具帮助文档
    explorer = HelpExplorer("my-tool")
    help_docs = await explorer.explore()

    # 4. 生成技能文件
    generator = SkillGenerator(llm_service)
    skill = await generator.generate("my-tool", "1.0.0", help_docs)

    # 5. 保存技能
    skill_manager.save_skill(skill)
    print(f"技能已保存: {skill.metadata.tool_name}")

asyncio.run(learn_my_tool())
```

### 生成命令

```python
from dancli.llm.prompts import PromptTemplate
from dancli.llm.service import LLMService
from dancli.skills.manager import SkillManager

async def generate_command(user_input: str):
    # 加载技能
    skill_manager = SkillManager("~/.dancli/skills")
    skill = skill_manager.get_skill("my-tool")

    # 搜索相关内容
    relevant = skill_manager.search_relevant(user_input, "my-tool")

    # 构建 prompt
    prompt = PromptTemplate.COMMAND_GENERATION_PROMPT.format(
        user_input=user_input,
        skill_content=relevant,
        cwd="/current/working/dir",
        learned_tools="my-tool",
        target_tool="my-tool",
    )

    # 调用 LLM
    messages = [
        {"role": "system", "content": PromptTemplate.SYSTEM_PROMPT},
        {"role": "user", "content": prompt},
    ]

    response = await llm_service.chat(messages)
    return response
```

### 在你的项目中集成

假设你有一个 CLI 工具 `mycli`，你想让用户可以用自然语言使用它：

```python
# mycli_wrapper.py
import asyncio
import sys
from dancli.config.manager import ConfigManager
from dancli.llm.service import LLMService
from dancli.skills.manager import SkillManager
from dancli.executor.runner import CommandRunner
from dancli.executor.safety import SafetyChecker

class MyCLIWrapper:
    def __init__(self):
        self.config = ConfigManager().load()
        self.llm = LLMService(self.config.llm)
        self.skills = SkillManager(self.config.skills_dir)
        self.executor = CommandRunner(SafetyChecker())

    async def run(self, user_input: str):
        # 检查是否已学习 mycli
        if not self.skills.skill_exists("mycli"):
            print("正在学习 mycli...")
            from dancli.learner.explorer import HelpExplorer
            from dancli.learner.generator import SkillGenerator

            explorer = HelpExplorer("mycli")
            help_docs = await explorer.explore()

            generator = SkillGenerator(self.llm)
            skill = await generator.generate("mycli", "1.0.0", help_docs)
            self.skills.save_skill(skill)

        # 生成命令
        relevant = self.skills.search_relevant(user_input, "mycli")
        # ... 调用 LLM 生成命令
        # ... 执行命令

# 使用
wrapper = MyCLIWrapper()
asyncio.run(wrapper.run("初始化项目"))
```

## 🏗️ 项目结构

```
DanCLI/
├── dancli/
│   ├── config/          # 配置管理
│   ├── executor/        # 命令执行与安全检查
│   ├── learner/         # 帮助文档探索与技能生成
│   ├── llm/             # LLM 服务与提示词
│   ├── skills/          # 技能管理
│   ├── tui/             # TUI 界面
│   ├── cli.py           # 简单 CLI 版本
│   └── main.py          # 主入口
├── tests/               # 测试
├── pyproject.toml       # Poetry 配置
└── README.md           # 本文件
```

## ⚙️ 配置说明

### 环境变量

```bash
# API 配置
export DANCLI_API_KEY="sk-xxx"
export DANCLI_API_BASE="https://api.openai.com/v1"
export DANCLI_MODEL="gpt-4"

# 或者使用配置文件
export DANCLI_CONFIG="/path/to/config.yaml"
```

### 配置文件位置

- Linux/macOS: `~/.dancli/config.yaml`
- Windows: `%USERPROFILE%\.dancli\config.yaml`

### 技能文件位置

- Linux/macOS: `~/.dancli/skills/`
- Windows: `%USERPROFILE%\.dancli\skills\`

## 🛠️ 开发

### 安装开发依赖

```bash
poetry install --with dev
```

### 运行测试

```bash
pytest

# 或运行特定测试
python test_dancli.py
python test_learn_git.py
```

### 代码格式化

```bash
black dancli/
isort dancli/
```

## 📝 技能文件格式

DanCLI 生成的技能文件是标准 Markdown，包含以下章节：

```markdown
---
tool: git
version: 2.34.1
study_date: 2024-01-15
---

# Git 技能文档

## 工具简介
...

## 命令树概览
| 分类 | 子命令 | 功能简述 |
...

## 常用工作流
### 工作流 1: xxx
```bash
# 命令示例
```

## 子命令详解
### git xxx
**用途说明**: ...
**完整语法**: ...
**常用参数**: ...
**示例**: ...
```

你可以手动编辑这些 Markdown 文件来补充或修正内容。

## 🤝 贡献

欢迎提交 Issue 和 PR！

## 📄 许可证

MIT License
