# DanCLI 快速开始

## 安装

```bash
# 克隆并安装
git clone <your-repo-url> DanCLI
cd DanCLI
pip install -e .
```

## 配置

```bash
# 创建配置文件
mkdir -p ~/.dancli
cat > ~/.dancli/config.yaml << 'EOF'
llm:
  provider: openai
  api_base_url: https://your-api-endpoint.com/v1
  api_key: sk-your-api-key
  model_name: gpt-4
  temperature: 0.3
  timeout: 120
  max_tokens: 4096
EOF
```

## 使用

### 1. 启动 DanCLI

```bash
# TUI 版本
dancli
# 或
python -m dancli.main

# 简单 CLI 版本
python -m dancli.cli
```

### 2. 学习 CLI 工具

```
DanCLI > /learn git
DanCLI > /learn docker
DanCLI > /learn kubectl
```

### 3. 自然语言操作

```
DanCLI > 查看当前 git 状态
DanCLI > 创建一个叫 feature-login 的分支
DanCLI > 提交所有更改到 git
DanCLI > 把代码推送到远程仓库
```

## 在你的项目中使用

```python
import asyncio
from dancli.config.models import AppConfig, LLMConfig
from dancli.llm.service import LLMService
from dancli.skills.manager import SkillManager

async def main():
    # 配置
    config = AppConfig(
        llm=LLMConfig(
            provider="openai",
            api_base_url="https://your-api.com/v1",
            api_key="your-api-key",
            model_name="gpt-4",
        )
    )

    # 初始化
    llm = LLMService(config.llm)
    skills = SkillManager(config.skills_dir)

    # 加载已学习的技能
    skill = skills.get_skill("git")
    print(f"已学习 {skill.metadata.total_commands} 个 git 命令")

asyncio.run(main())
```

## 项目结构

```
~/.dancli/
├── config.yaml          # 配置文件
├── history.json         # 历史记录
└── skills/              # 技能文件
    ├── git.md           # git 技能
    ├── docker.md        # docker 技能
    └── ...
```

## 更多示例

查看 `examples/` 目录：
- `integrate_with_your_cli.py` - 集成到你的 CLI 工具
- `install_and_use.py` - 完整安装指南

查看 `test_*.py` 文件了解测试用法。
