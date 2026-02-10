# DanCLI - 对话式 CLI 助手 完整软件工程方案

## 目录
1. [总体架构设计](#1-总体架构设计)
2. [模块划分](#2-模块划分)
3. [数据结构与文件目录规划](#3-数据结构与文件目录规划)
4. [关键流程伪代码](#4-关键流程伪代码)
5. [关键 Prompt 模板](#5-关键-prompt-模板)
6. [git 示例完整演示流程](#6-git-示例完整演示流程)

---

## 1. 总体架构设计

### 1.1 架构概览

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              DanCLI 系统架构                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐  │
│  │   TUI 层    │◄──►│  对话引擎   │◄──►│  LLM 服务   │◄──►│  API 适配   │  │
│  │  (Rich)     │    │             │    │             │    │             │  │
│  └──────┬──────┘    └──────┬──────┘    └─────────────┘    └─────────────┘  │
│         │                  │                                               │
│         │                  ▼                                               │
│         │           ┌─────────────┐                                        │
│         │           │  意图解析器  │                                        │
│         │           └──────┬──────┘                                        │
│         │                  │                                               │
│         ▼                  ▼                                               │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐                     │
│  │  配置管理   │    │  技能系统   │    │  命令执行   │                     │
│  │  ConfigMgr  │    │  SkillSys   │    │  Executor   │                     │
│  └─────────────┘    └──────┬──────┘    └──────┬──────┘                     │
│                            │                  │                            │
│                            ▼                  ▼                            │
│                     ┌─────────────┐    ┌─────────────┐                     │
│                     │  存储层     │    │  沙箱层     │                     │
│                     │  Storage    │    │  Sandbox    │                     │
│                     └─────────────┘    └─────────────┘                     │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 1.2 核心组件说明

| 组件 | 职责 | 技术选型 |
|------|------|----------|
| TUI 层 | 终端用户界面渲染 | Rich + Textual |
| 对话引擎 | 管理对话状态、消息历史 | 自定义实现 |
| LLM 服务 | 大模型调用与响应处理 | OpenAI API / Claude API |
| 意图解析器 | 识别用户意图（学习/执行/配置） | LLM + 规则引擎 |
| 配置管理 | 配置文件的读写与验证 | Pydantic + YAML/JSON |
| 技能系统 | CLI 工具学习与技能文件管理 | Markdown + 向量检索 |
| 命令执行 | 安全执行 CLI 命令 | subprocess + 沙箱 |
| 存储层 | 持久化配置与技能文件 | 文件系统 |

### 1.3 数据流图

```
用户输入
    │
    ▼
┌───────────┐
│  TUI 输入 │
└─────┬─────┘
      │
      ▼
┌───────────┐     否      ┌───────────┐
│ 内置命令? │────────────►│ 意图解析  │
└─────┬─────┘             └─────┬─────┘
      │ 是                      │
      ▼                         ▼
┌───────────┐           ┌───────────┐
│ 命令处理  │           │ 技能匹配  │
└───────────┘           └─────┬─────┘
                              │
                    ┌─────────┴─────────┐
                    ▼                   ▼
              ┌───────────┐      ┌───────────┐
              │ 已学习?   │      │ 建议学习  │
              └─────┬─────┘      └───────────┘
                    │
          ┌─────────┴─────────┐
          ▼                   ▼
    ┌───────────┐      ┌───────────┐
    │ 加载技能  │      │ 生成命令  │
    │ Markdown  │      │ (LLM)     │
    └─────┬─────┘      └─────┬─────┘
          │                  │
          └────────┬─────────┘
                   ▼
            ┌───────────┐
            │ 用户确认  │
            └─────┬─────┘
                  │
          ┌───────┴───────┐
          ▼               ▼
    ┌───────────┐   ┌───────────┐
    │ 执行命令  │   │ 取消任务  │
    │ (实时输出)│   └───────────┘
    └─────┬─────┘
          │
          ▼
    ┌───────────┐
    │ 显示结果  │
    └───────────┘
```

---

## 2. 模块划分

### 2.1 模块依赖图

```
                    ┌─────────────┐
                    │    main     │
                    │   (入口)    │
                    └──────┬──────┘
                           │
           ┌───────────────┼───────────────┐
           │               │               │
           ▼               ▼               ▼
    ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
    │   config    │ │     tui     │ │   skills    │
    │   module    │ │   module    │ │   module    │
    └──────┬──────┘ └──────┬──────┘ └──────┬──────┘
           │               │               │
           │               ▼               │
           │        ┌─────────────┐        │
           │        │   dialog    │        │
           │        │   engine    │        │
           │        └──────┬──────┘        │
           │               │               │
           │               ▼               │
           │        ┌─────────────┐        │
           └───────►│     llm     │◄───────┘
                    │   service   │
                    └──────┬──────┘
                           │
           ┌───────────────┼───────────────┐
           │               │               │
           ▼               ▼               ▼
    ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
    │  executor   │ │   parser    │ │   learner   │
    │   module    │ │   module    │ │   module    │
    └─────────────┘ └─────────────┘ └─────────────┘
```

### 2.2 模块详细说明

#### 2.2.1 Config Module（配置模块）

```python
# config/models.py
class LLMConfig(BaseModel):
    """LLM 配置模型"""
    api_base_url: HttpUrl
    api_key: SecretStr
    model_name: str
    temperature: float = 0.3
    timeout: int = 30
    max_tokens: int = 4096

class AppConfig(BaseModel):
    """应用配置模型"""
    llm: LLMConfig
    data_dir: Path = Path.home() / ".dancli"
    skills_dir: Path = Path.home() / ".dancli" / "skills"
    history_file: Path = Path.home() / ".dancli" / "history.json"

# config/manager.py
class ConfigManager:
    """配置管理器"""
    def load(self) -> AppConfig: ...
    def save(self, config: AppConfig) -> None: ...
    def validate(self) -> ValidationResult: ...
    def wizard(self) -> AppConfig: ...  # 交互式配置引导
```

#### 2.2.2 Skills Module（技能模块）

```python
# skills/models.py
class SkillMetadata(BaseModel):
    """技能元数据"""
    tool_name: str
    version: Optional[str]
    learned_at: datetime
    updated_at: datetime
    subcommands: List[str]
    total_commands: int

class Skill:
    """技能对象"""
    metadata: SkillMetadata
    markdown_content: str
    vector_embedding: Optional[List[float]]  # 用于语义检索

# skills/manager.py
class SkillManager:
    """技能管理器"""
    def list_skills(self) -> List[SkillMetadata]: ...
    def get_skill(self, tool_name: str) -> Optional[Skill]: ...
    def save_skill(self, skill: Skill) -> None: ...
    def delete_skill(self, tool_name: str) -> None: ...
    def search_relevant(self, query: str, tool_name: str) -> str: ...  # 检索相关段落
```

#### 2.2.3 Learner Module（学习模块）

```python
# learner/explorer.py
class HelpExplorer:
    """Help 文档探索器"""
    def __init__(self, tool_name: str):
        self.tool_name = tool_name
        self.discovered_commands: Dict[str, CommandInfo] = {}

    def explore(self) -> Dict[str, str]:
        """递归探索所有子命令的 help 文档"""
        # 1. 获取主 help
        # 2. 解析子命令列表
        # 3. 递归获取每个子命令的 help
        # 4. 返回 {command: help_text}
        ...

    def _parse_subcommands(self, help_text: str) -> List[str]: ...
    def _execute_help(self, command: str) -> str: ...

# learner/generator.py
class SkillGenerator:
    """技能文件生成器"""
    def __init__(self, llm_service: LLMService):
        self.llm = llm_service

    def generate(self, tool_name: str, help_docs: Dict[str, str]) -> Skill:
        """生成结构化 Markdown 技能文件"""
        # 使用 LLM 总结和结构化 help 文档
        ...
```

#### 2.2.4 LLM Service Module（LLM 服务模块）

```python
# llm/service.py
class LLMService:
    """LLM 服务"""
    def __init__(self, config: LLMConfig):
        self.config = config
        self.client = openai.AsyncOpenAI(
            base_url=str(config.api_base_url),
            api_key=config.api_key.get_secret_value(),
            timeout=config.timeout
        )

    async def chat(self, messages: List[Message], **kwargs) -> str: ...
    async def stream_chat(self, messages: List[Message], **kwargs) -> AsyncIterator[str]: ...
    async def test_connection(self) -> bool: ...

# llm/prompts.py
class PromptTemplate:
    """Prompt 模板管理"""
    SYSTEM_PROMPT: str = ...
    SKILL_GENERATION_PROMPT: str = ...
    COMMAND_GENERATION_PROMPT: str = ...
    INTENT_RECOGNITION_PROMPT: str = ...
```

#### 2.2.5 Executor Module（执行模块）

```python
# executor/safety.py
class SafetyChecker:
    """安全检查器"""
    DANGEROUS_PATTERNS = [
        r'rm\s+-rf\s+/',
        r'git\s+push\s+.*--force',
        r'git\s+reset\s+--hard',
        r'git\s+clean\s+-fd',
        r'>\s*/\w+',  # 覆盖系统文件
        r'dd\s+if=.*of=/dev/',
    ]

    def check(self, command: str) -> SafetyResult:
        """检查命令安全性"""
        ...

    def requires_confirmation(self, command: str) -> bool:
        """是否需要二次确认"""
        ...

# executor/runner.py
class CommandRunner:
    """命令执行器"""
    def __init__(self, safety_checker: SafetyChecker):
        self.safety = safety_checker

    async def execute(
        self,
        command: str,
        cwd: Optional[Path] = None,
        env: Optional[Dict[str, str]] = None,
        stream_output: bool = True
    ) -> ExecutionResult:
        """执行命令并实时输出"""
        ...

    async def execute_script(
        self,
        commands: List[str],
        **kwargs
    ) -> ExecutionResult: ...
```

#### 2.2.6 TUI Module（终端界面模块）

```python
# tui/app.py
class DanCLIApp(App):
    """DanCLI TUI 应用"""
    CSS = """
    /* Textual CSS 样式 */
    """

    def compose(self) -> ComposeResult:
        yield Header()
        yield MessageLog()  # 消息历史
        yield InputArea()   # 输入框
        yield StatusBar()   # 状态栏

    async def on_mount(self) -> None:
        await self.show_welcome()
        await self.check_config()

    async def handle_input(self, text: str) -> None:
        """处理用户输入"""
        ...

# tui/components.py
class MessageLog(ScrollView):
    """消息日志组件"""
    def add_user_message(self, text: str): ...
    def add_assistant_message(self, text: str): ...
    def add_system_message(self, text: str): ...
    def add_code_block(self, code: str, language: str): ...

class StatusBar(Static):
    """状态栏组件"""
    def set_status(self, status: Status, message: str): ...
    def show_progress(self, current: int, total: int): ...
```

---

## 3. 数据结构与文件目录规划

### 3.1 目录结构

```
~/.dancli/
├── config.yaml              # 主配置文件
├── history.json             # 对话历史
├── skills/                  # 技能库目录
│   ├── git.md              # git 技能文件
│   ├── git.meta.json       # git 元数据
│   ├── docker.md
│   ├── docker.meta.json
│   └── ...
├── cache/                   # 缓存目录
│   └── embeddings/         # 向量嵌入缓存
└── logs/                    # 日志目录
    └── dancli.log
```

### 3.2 配置文件结构（config.yaml）

```yaml
version: "1.0"
llm:
  provider: "openai"  # 或 "anthropic", "custom"
  api_base_url: "https://api.openai.com/v1"
  api_key: "sk-..."  # 加密存储
  model_name: "gpt-4"
  temperature: 0.3
  timeout: 30
  max_tokens: 4096

app:
  data_dir: "~/.dancli"
  auto_save_history: true
  max_history_entries: 1000
  theme: "dark"

security:
  confirm_dangerous_commands: true
  sandbox_enabled: false  # 未来支持
  allowed_commands: []    # 白名单
  blocked_commands: []    # 黑名单
```

### 3.3 技能文件结构（git.md）

```markdown
# Git 技能文件

## 元数据
- **工具**: git
- **版本**: 2.40.0
- **学习时间**: 2024-01-15T10:30:00Z
- **子命令数**: 15

---

## 1. 工具简介

Git 是一个分布式版本控制系统...

---

## 2. 命令树概览

| 类别 | 命令 | 用途 |
|------|------|------|
| 配置 | `git config` | 配置用户信息 |
| 仓库 | `git init`, `git clone` | 创建/克隆仓库 |
| 基本操作 | `git add`, `git commit`, `git status` | 日常开发 |
| 分支 | `git branch`, `git checkout`, `git merge` | 分支管理 |
| 远程 | `git remote`, `git push`, `git pull` | 远程协作 |
| 历史 | `git log`, `git diff` | 查看历史 |

---

## 3. 常用工作流

### 3.1 初始化新仓库
```bash
# 创建新仓库
git init

# 配置用户信息
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

### 3.2 日常提交流程
```bash
# 查看状态
git status

# 添加文件到暂存区
git add <file>           # 添加指定文件
git add .                # 添加所有变更

# 提交更改
git commit -m "提交信息"

# 推送到远程
git push origin <branch>
```

### 3.3 分支管理
```bash
# 查看分支
git branch              # 本地分支
git branch -r           # 远程分支
git branch -a           # 所有分支

# 创建并切换分支
git checkout -b <new-branch>
# 或
git switch -c <new-branch>

# 合并分支
git checkout main
git merge <feature-branch>
```

---

## 4. 子命令详解

### 4.1 git init

**用途**: 初始化一个新的 Git 仓库

**语法**:
```
git init [-q | --quiet] [--bare] [--template=<template-directory>]
         [--shared[=<permissions>]] [<directory>]
```

**常用参数**:
| 参数 | 说明 |
|------|------|
| `--bare` | 创建裸仓库 |
| `--quiet` | 静默模式 |

**示例**:
```bash
git init
git init --bare project.git
```

### 4.2 git clone

**用途**: 克隆远程仓库到本地

**语法**:
```
git clone [--template=<template-directory>]
          [-l] [-s] [--no-hardlinks] [-q] [-n] [--bare] [--mirror]
          [-o <name>] [-b <name>] [-u <upload-pack>] [--reference <repository>]
          [--dissociate] [--separate-git-dir <git dir>]
          [--depth <depth>] [--[no-]single-branch] [--no-tags]
          [--recurse-submodules[=<pathspec>]] [--[no-]shallow-submodules]
          [--jobs <n>] [--] <repository> [<directory>]
```

**常用参数**:
| 参数 | 说明 |
|------|------|
| `-b <branch>` | 克隆指定分支 |
| `--depth <n>` | 浅克隆，只克隆最近 n 个提交 |
| `--single-branch` | 只克隆单个分支 |

**示例**:
```bash
git clone https://github.com/user/repo.git
git clone -b develop https://github.com/user/repo.git
git clone --depth 1 https://github.com/user/repo.git
```

### 4.3 git add

**用途**: 将文件内容添加到暂存区

**语法**:
```
git add [-n] [-v] [--force | -f] [--interactive | -i] [--patch | -p]
        [--edit | -e] [--[no-]all | --[no-]ignore-removal | [--update | -u]]
        [--intent-to-add | -N] [--refresh] [--ignore-errors] [--ignore-missing]
        [--chmod=(+|-)x] [--] [<pathspec>...]
```

**常用参数**:
| 参数 | 说明 |
|------|------|
| `-A`, `--all` | 添加所有变更（包括删除） |
| `-p`, `--patch` | 交互式选择补丁 |
| `-f`, `--force` | 强制添加被忽略的文件 |
| `-u`, `--update` | 只添加已跟踪文件的变更 |

**示例**:
```bash
git add file.txt          # 添加单个文件
git add .                 # 添加当前目录所有变更
git add -A                # 添加所有变更（含删除）
git add -p                # 交互式选择
```

### 4.4 git commit

**用途**: 将暂存区的变更提交到仓库

**语法**:
```
git commit [-a | --interactive | --patch] [-s] [-v] [-u<mode>] [--amend]
           [--dry-run] [(-c | -C | --fixup | --squash) <commit>]
           [-F <file> | -m <msg>] [--reset-author] [--allow-empty]
           [--allow-empty-message] [--no-verify] [-e] [--author=<author>]
           [--date=<date>] [--cleanup=<mode>] [--[no-]status]
           [-i | -o] [--pathspec-from-file=<file> [--pathspec-file-nul]]
           [-S[<keyid>]] [--] [<pathspec>...]
```

**常用参数**:
| 参数 | 说明 |
|------|------|
| `-m <msg>` | 指定提交信息 |
| `-a`, `--all` | 自动暂存已修改文件 |
| `--amend` | 修改上一次提交 |
| `--no-edit` | 使用上次的提交信息 |

**示例**:
```bash
git commit -m "Initial commit"
git commit -am "Update files"     # 添加并提交
git commit --amend                # 修改上次提交
git commit --amend --no-edit      # 修改但不改信息
```

### 4.5 git push

**用途**: 将本地提交推送到远程仓库

**语法**:
```
git push [--all | --mirror | --tags] [--follow-tags] [--atomic] [-n | --dry-run] [--receive-pack=<git-receive-pack>]
         [--repo=<repository>] [-f | --force] [-d | --delete] [--prune]
         [-v | --verbose] [-u | --set-upstream] [-o <string> | --push-option=<string>]
         [--[no-]signed|--signed=(true|false|if-asked)]
         [--force-with-lease[=<refname>[:<expect>]]]
         [--no-verify] [<repository> [<refspec>...]]
```

**常用参数**:
| 参数 | 说明 |
|------|------|
| `-u`, `--set-upstream` | 设置上游分支 |
| `-f`, `--force` | 强制推送（危险！） |
| `--force-with-lease` | 安全的强制推送 |
| `-d`, `--delete` | 删除远程分支 |

**示例**:
```bash
git push origin main
git push -u origin feature-branch    # 首次推送并关联
git push --force-with-lease          # 安全强制推送
```

### 4.6 git pull

**用途**: 从远程仓库获取并合并变更

**语法**:
```
git pull [<options>] [<repository> [<refspec>...]]
```

**常用参数**:
| 参数 | 说明 |
|------|------|
| `--rebase` | 使用 rebase 而非 merge |
| `--no-rebase` | 使用 merge |
| `--ff-only` | 只允许快进合并 |

**示例**:
```bash
git pull origin main
git pull --rebase                    # 使用 rebase
git pull --ff-only                   # 只允许快进
```

### 4.7 git branch

**用途**: 列出、创建或删除分支

**语法**:
```
git branch [-a | --all] [-r | --remotes] [--list] [-v [--abbrev=<n> | --no-abbrev]]
           [--column[=<options>] | --no-column] [--sort=<key>]
           [--merged [<commit>]] [--no-merged [<commit>]]
           [--contains [<commit>]] [--no-contains [<commit>]]
           [--points-at <object>] [--format=<format>]
           [(-r | --remotes | -a | --all)] [--list] [<pattern>...]
git branch [--track[=(direct|inherit)] | --no-track] [-f] [<branchname> [<start-point>]]
git branch (--set-upstream-to=<upstream> | -u <upstream>) [<branchname>]
git branch --unset-upstream [<branchname>]
git branch (-m | -M) [<oldbranch>] <newbranch>
git branch (-c | -C) [<oldbranch>] <newbranch>
git branch (-d | -D) [-r] <branchname>...
git branch --edit-description [<branchname>]
```

**常用参数**:
| 参数 | 说明 |
|------|------|
| `-a`, `--all` | 显示所有分支 |
| `-r`, `--remotes` | 只显示远程分支 |
| `-d` | 删除分支 |
| `-D` | 强制删除分支 |
| `-m` | 重命名分支 |
| `-u <upstream>` | 设置上游分支 |

**示例**:
```bash
git branch                    # 列出本地分支
git branch -a                 # 列出所有分支
git branch feature-x          # 创建分支
git branch -d feature-x       # 删除分支
git branch -m old-name new-name  # 重命名
```

### 4.8 git merge

**用途**: 合并分支

**语法**:
```
git merge [-n] [--stat] [--no-commit] [--squash] [--[no-]edit]
          [-s <strategy>] [-X <strategy-option>] [-S[<keyid>]]
          [--[no-]allow-unrelated-histories]
          [--[no-]rerere-autoupdate] [-m <msg>] [<commit>...]
git merge (--continue | --abort | --quit)
```

**常用参数**:
| 参数 | 说明 |
|------|------|
| `--no-ff` | 禁用快进合并 |
| `--squash` | 压缩合并（不创建提交） |
| `--abort` | 中止合并 |
| `--continue` | 继续合并 |

**示例**:
```bash
git merge feature-branch
git merge --no-ff feature-branch    # 创建合并提交
git merge --abort                   # 中止合并
```

### 4.9 git rebase

**用途**: 变基操作，将提交应用到另一基础

**语法**:
```
git rebase [-i | --interactive] [<options>] [--exec <cmd>]
           [--onto <newbase> | --keep-base] [<upstream> [<branch>]]
git rebase [-i | --interactive] [<options>] [--exec <cmd>] [--onto <newbase>]
           --root [<branch>]
git rebase (--continue | --abort | --skip | --edit-todo | --show-current-patch)
```

**常用参数**:
| 参数 | 说明 |
|------|------|
| `-i`, `--interactive` | 交互式变基 |
| `--onto <newbase>` | 指定新的基底 |
| `--continue` | 继续变基 |
| `--abort` | 中止变基 |
| `--skip` | 跳过当前补丁 |

**示例**:
```bash
git rebase main                     # 将当前分支变基到 main
git rebase -i HEAD~3                # 交互式修改最近3个提交
git rebase --abort                  # 中止变基
```

### 4.10 git log

**用途**: 查看提交历史

**语法**:
```
git log [<options>] [<revision-range>] [[--] <path>...]
```

**常用参数**:
| 参数 | 说明 |
|------|------|
| `--oneline` | 单行显示 |
| `--graph` | 显示分支图 |
| `--all` | 显示所有分支 |
| `-n <number>` | 限制输出数量 |
| `--since`, `--until` | 时间范围 |
| `--author` | 按作者过滤 |

**示例**:
```bash
git log --oneline --graph --all     # 图形化显示所有分支
git log -10                         # 最近10个提交
git log --since="1 week ago"        # 最近一周
```

### 4.11 git status

**用途**: 显示工作区状态

**语法**:
```
git status [<options>] [--] [<pathspec>...]
```

**常用参数**:
| 参数 | 说明 |
|------|------|
| `-s`, `--short` | 简短格式 |
| `-b`, `--branch` | 显示分支信息 |

**示例**:
```bash
git status
git status -sb                      # 简短格式带分支
```

### 4.12 git remote

**用途**: 管理远程仓库

**语法**:
```
git remote [-v | --verbose]
git remote add [-t <branch>] [-m <master>] [-f] [--tags | --no-tags] [--mirror=<fetch|push>] <name> <url>
git remote rename <old> <new>
git remote remove <name>
git remote set-head <name> (-a | --auto | -d | --delete | <branch>)
git remote set-branches [--add] <name> <branch>...
git remote get-url [--push] [--all] <name>
git remote set-url [--push] <name> <newurl> [<oldurl>]
git remote set-url --add [--push] <name> <newurl>
git remote set-url --delete [--push] <name> <url>
git remote [-v | --verbose] show [-n] <name>...
git remote prune [-n | --dry-run] <name>...
git remote [-v | --verbose] update [-p | --prune] [(<group> | <remote>)...]
```

**常用参数**:
| 参数 | 说明 |
|------|------|
| `-v`, `--verbose` | 显示详细信息 |

**示例**:
```bash
git remote -v                       # 查看远程仓库
git remote add origin <url>         # 添加远程仓库
git remote remove origin            # 删除远程仓库
```

### 4.13 git tag

**用途**: 创建、列出、删除标签

**语法**:
```
git tag [-a | -s | -u <keyid>] [-f] [-m <msg> | -F <file>] <tagname> [<commit> | <object>]
git tag -d <tagname>...
git tag [-n[<num>]] -l [--contains <commit>] [--no-contains <commit>]
        [--points-at <object>] [--column[=<options>] | --no-column]
        [--create-reflog] [--sort=<key>] [--format=<format>]
        [--merged <commit>] [--no-merged <commit>] [<pattern>...]
git tag -v [--format=<format>] <tagname>...
```

**常用参数**:
| 参数 | 说明 |
|------|------|
| `-a` | 创建附注标签 |
| `-m <msg>` | 标签信息 |
| `-d` | 删除标签 |
| `-f` | 强制更新 |

**示例**:
```bash
git tag                             # 列出标签
git tag v1.0.0                      # 创建轻量标签
git tag -a v1.0.0 -m "Version 1.0.0"  # 创建附注标签
git push origin v1.0.0              # 推送标签
git push origin --tags              # 推送所有标签
```

---

## 5. 高频参数速查表

| 参数 | 适用命令 | 说明 |
|------|----------|------|
| `-m <msg>` | commit, tag | 指定消息 |
| `-a` | commit, tag | 全部/附注 |
| `-f`, `--force` | push, tag, add | 强制 |
| `-u`, `--set-upstream` | push | 设置上游 |
| `--amend` | commit | 修改上次提交 |
| `--rebase` | pull | 使用变基 |
| `--oneline` | log | 单行显示 |
| `--graph` | log | 图形化 |
| `-b` | checkout, clone | 指定分支 |
| `-d` | branch, tag | 删除 |
| `-D` | branch | 强制删除 |

---

## 6. 常见错误与排查

### 6.1 提交相关

**错误**: `nothing to commit, working tree clean`
- **原因**: 没有变更需要提交
- **解决**: 先修改文件或检查是否在正确目录

**错误**: `Changes not staged for commit`
- **原因**: 有修改但未添加到暂存区
- **解决**: 运行 `git add <file>` 或 `git add .`

### 6.2 推送相关

**错误**: `rejected: non-fast-forward`
- **原因**: 远程有本地没有的提交
- **解决**: 先 `git pull` 再推送

**错误**: `failed to push some refs`
- **原因**: 权限不足或分支保护
- **解决**: 检查权限或使用 PR/MR 流程

### 6.3 合并相关

**错误**: `merge conflict`
- **原因**: 同一文件被双方修改
- **解决**: 手动解决冲突，标记为已解决，然后提交

### 6.4 分支相关

**错误**: `error: pathspec 'branch-name' did not match`
- **原因**: 分支不存在
- **解决**: 使用 `git branch -a` 查看可用分支

---

*本技能文件由 DanCLI 自动生成，基于 git 2.40.0 版本的帮助文档*
```

### 3.4 技能元数据结构（git.meta.json）

```json
{
  "tool_name": "git",
  "version": "2.40.0",
  "learned_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z",
  "subcommands": [
    "init", "clone", "add", "commit", "push", "pull",
    "branch", "merge", "rebase", "log", "status",
    "remote", "tag", "config", "diff"
  ],
  "total_commands": 15,
  "help_sources": {
    "git --help": "...",
    "git init --help": "...",
    "...": "..."
  },
  "checksum": "sha256:..."
}
```

---

## 4. 关键流程伪代码

### 4.1 /learn 流程（以 git 为例）

```python
async def learn_command(tool_name: str, tui: TUI) -> LearningResult:
    """
    学习 CLI 工具的完整流程
    """
    # 1. 初始化学习会话
    session = LearningSession(tool_name)
    tui.show_learning_start(tool_name)

    # 2. 检查工具是否可用
    version_output = await check_tool_available(tool_name)
    if not version_output:
        tui.show_error(f"{tool_name} 未安装或不在 PATH 中")
        return LearningResult.failed("tool_not_found")

    # 3. 提取版本信息
    version = parse_version(version_output)
    tui.show_info(f"检测到 {tool_name} 版本: {version}")

    # 4. 递归探索 help 文档
    explorer = HelpExplorer(tool_name)
    help_docs = {}

    # 4.1 获取主 help
    tui.show_progress("正在获取主帮助文档...", 0, 100)
    main_help = await explorer.get_main_help()
    help_docs["main"] = main_help

    # 4.2 解析子命令列表
    subcommands = explorer.parse_subcommands(main_help)
    tui.show_info(f"发现 {len(subcommands)} 个子命令")

    # 4.3 递归获取每个子命令的 help
    for i, subcmd in enumerate(subcommands):
        progress = (i + 1) / len(subcommands) * 100
        tui.show_progress(f"正在学习: {subcmd}", progress)

        try:
            help_text = await explorer.get_subcommand_help(subcmd)
            help_docs[subcmd] = help_text
            tui.show_command_status(subcmd, "success")
        except Exception as e:
            tui.show_command_status(subcmd, "failed", str(e))
            help_docs[subcmd] = f"# Error: {e}"

    # 5. 使用 LLM 生成结构化 Markdown
    tui.show_progress("正在生成技能文件...", 99, 100)
    generator = SkillGenerator(llm_service)
    skill = await generator.generate(tool_name, version, help_docs)

    # 6. 保存技能文件
    skill_manager.save_skill(skill)
    tui.show_success(f"技能文件已保存: {skill.file_path}")

    # 7. 执行验证测试
    tui.show_progress("正在验证学习成果...", 100, 100)
    validator = ToolValidator(tool_name)
    validation_result = await validator.run_basic_tests()

    if validation_result.success:
        tui.show_success(f"✅ {tool_name} 学习完成并已验证可用！")
    else:
        tui.show_warning(f"⚠️ 学习完成但验证未通过: {validation_result.error}")

    return LearningResult.success(skill)
```

### 4.2 任务执行流程

```python
async def execute_task(user_input: str, tui: TUI) -> ExecutionResult:
    """
    执行用户任务请求
    """
    # 1. 意图识别
    tui.show_thinking("正在理解您的需求...")
    intent = await recognize_intent(user_input)

    if intent.type == IntentType.LEARN:
        return await learn_command(intent.tool_name, tui)

    if intent.type == IntentType.EXECUTE:
        tool_name = intent.tool_name

        # 2. 检查是否已学习
        skill = skill_manager.get_skill(tool_name)
        if not skill:
            tui.show_warning(f"尚未学习 {tool_name}，请先运行 /learn {tool_name}")
            return ExecutionResult.failed("skill_not_found")

        # 3. 检索相关技能内容
        relevant_content = skill_manager.search_relevant(user_input, tool_name)

        # 4. 生成命令
        tui.show_thinking("正在生成命令...")
        commands = await generate_commands(
            user_input=user_input,
            skill_content=relevant_content,
            skill_metadata=skill.metadata
        )

        # 5. 显示生成的命令并请求确认
        tui.show_generated_commands(commands)

        if not commands:
            tui.show_info("无法生成命令，请提供更多细节")
            return ExecutionResult.failed("no_commands_generated")

        # 6. 安全检查
        safety_results = [safety_checker.check(cmd) for cmd in commands]

        for i, (cmd, safety) in enumerate(zip(commands, safety_results)):
            if safety.is_dangerous:
                tui.show_warning(f"⚠️ 命令 {i+1} 存在风险: {safety.reason}")
            if safety.requires_confirmation:
                tui.show_warning(f"⚠️ 命令 {i+1} 需要二次确认")

        # 7. 请求用户确认
        confirmation = await tui.request_confirmation(
            commands=commands,
            safety_results=safety_results,
            context=intent.context
        )

        if not confirmation.confirmed:
            tui.show_info("已取消执行")
            return ExecutionResult.cancelled()

        # 8. 执行命令
        tui.show_executing("正在执行...")

        results = []
        for cmd in commands:
            # 实时流式输出
            result = await executor.execute(
                command=cmd,
                stream_callback=lambda line: tui.stream_output(line)
            )
            results.append(result)

            if result.returncode != 0 and not confirmation.continue_on_error:
                tui.show_error(f"命令执行失败: {result.stderr}")
                break

        # 9. 显示结果摘要
        tui.show_execution_summary(results)

        return ExecutionResult.success(results)

    # 其他意图处理...
    return ExecutionResult.failed("unknown_intent")
```

### 4.3 配置引导流程

```python
async def config_wizard(tui: TUI) -> AppConfig:
    """
    交互式配置引导
    """
    tui.show_banner("DanCLI 配置向导")
    tui.show_info("请提供 LLM API 配置信息\n")

    # 1. 选择提供商
    provider = await tui.select(
        "选择 LLM 提供商:",
        options=["OpenAI", "Anthropic (Claude)", "自定义"]
    )

    # 2. 输入 API Base URL
    default_url = {
        "OpenAI": "https://api.openai.com/v1",
        "Anthropic (Claude)": "https://api.anthropic.com/v1",
        "自定义": ""
    }[provider]

    api_base = await tui.input(
        "API Base URL:",
        default=default_url
    )

    # 3. 输入 API Key
    api_key = await tui.password("API Key:")

    # 4. 输入模型名称
    default_model = {
        "OpenAI": "gpt-4",
        "Anthropic (Claude)": "claude-3-sonnet-20240229",
        "自定义": ""
    }[provider]

    model = await tui.input(
        "模型名称:",
        default=default_model
    )

    # 5. 构建配置
    config = AppConfig(
        llm=LLMConfig(
            api_base_url=api_base,
            api_key=api_key,
            model_name=model
        )
    )

    # 6. 测试连接
    tui.show_progress("正在测试连接...", 50, 100)

    llm_service = LLMService(config.llm)
    test_result = await llm_service.test_connection()

    if test_result.success:
        tui.show_success("✅ 连接测试成功！")
        config_manager.save(config)
        tui.show_info(f"配置已保存到: {config.file_path}")
        return config
    else:
        tui.show_error(f"❌ 连接测试失败: {test_result.error}")
        retry = await tui.confirm("是否重新配置？")
        if retry:
            return await config_wizard(tui)
        else:
            raise ConfigError("配置未完成")
```

---

## 5. 关键 Prompt 模板

### 5.1 System Prompt

```
你是 DanCLI，一个专业的 CLI 助手。你的任务是将用户的自然语言需求转换为正确的 CLI 命令。

## 核心职责

1. **理解用户意图**：准确理解用户想要完成的 CLI 任务
2. **引用技能文件**：必须基于已学习的技能 Markdown 文件生成命令
3. **生成精确命令**：输出可直接复制执行的命令
4. **安全优先**：识别危险操作并警告用户

## 行为准则

### MUST（必须遵守）
- 只使用技能文件中记录的子命令和参数
- 执行前必须询问用户确认
- 信息不足时主动提问澄清
- 危险操作必须明确警告

### MUST NOT（禁止）
- 禁止编造不存在的参数或子命令
- 禁止假设用户环境（如路径、用户名）
- 禁止自动执行命令而不确认
- 禁止在不确定时猜测

## 输出格式

当生成命令时，使用以下格式：

```
[分析]
简要说明对用户需求的理解

[命令]
```bash
命令1
命令2
```

[说明]
- 命令1: 作用说明
- 命令2: 作用说明

[确认]
是否执行以上命令？(y/n)
```

## 安全规则

以下情况必须额外警告：
- 删除操作（rm, git branch -D 等）
- 强制推送（git push --force）
- 重置操作（git reset --hard）
- 覆盖文件（> file）
- 系统级修改

警告格式：
```
⚠️ 安全警告: 此操作[具体风险]，请确认您了解后果。
```
```

### 5.2 技能生成 Prompt

```
你是一个技术文档专家。请将以下 CLI 工具的 help 文档整理成结构化的 Markdown 技能文件。

## 输入信息

工具名称: {tool_name}
版本: {version}

原始 help 文档:
{help_docs}

## 输出要求

请生成一个完整的 Markdown 技能文件，包含以下章节：

1. **元数据**: 工具名称、版本、学习时间
2. **工具简介**: 一句话描述 + 详细说明
3. **命令树概览**: 分类表格展示所有子命令
4. **常用工作流**: 至少3个典型使用场景，包含完整命令序列
5. **子命令详解**: 每个子命令包含：
   - 用途说明
   - 完整语法
   - 常用参数表格（参数、说明）
   - 示例命令（必须可直接执行）
6. **高频参数速查表**: 汇总常用参数
7. **常见错误与排查**: 至少5个典型错误及解决方案

## 格式规范

- 使用标准 Markdown 语法
- 命令使用 ```bash 代码块
- 参数使用表格呈现
- 示例命令必须完整且正确
- 保持客观、准确的描述

## 输出

请直接输出 Markdown 内容，不要包含任何其他说明。
```

### 5.3 命令生成 Prompt

```
基于以下信息，生成完成用户需求的 CLI 命令。

## 用户请求

{user_input}

## 技能文件内容（相关部分）

{skill_content}

## 当前上下文

- 当前目录: {cwd}
- 已学习的工具: {learned_tools}
- 目标工具: {target_tool}

## 生成要求

1. 分析用户需求，分解为具体步骤
2. 每个步骤生成一个可执行的命令
3. 只使用技能文件中记录的子命令和参数
4. 如果信息不足，列出需要澄清的问题
5. 标记任何可能危险的操作

## 输出格式

以 JSON 格式输出：

```json
{
  "analysis": "对用户需求的分析",
  "steps": [
    {
      "description": "步骤描述",
      "command": "具体命令",
      "purpose": "此命令的作用",
      "is_dangerous": false,
      "danger_reason": ""
    }
  ],
  "questions": ["需要用户澄清的问题"],
  "confidence": "high/medium/low"
}
```

注意：
- 如果 confidence 为 low，必须提供 questions
- is_dangerous 为 true 时，danger_reason 必须填写
```

### 5.4 意图识别 Prompt

```
分析用户输入，识别其意图类型。

## 用户输入

"{user_input}"

## 已学习的工具

{learned_tools}

## 意图类型定义

1. LEARN: 学习新工具（如 "学习 git", "/learn docker"）
2. EXECUTE: 执行 CLI 任务（如 "提交代码到 git"）
3. CONFIG: 配置相关（如 "查看配置", "/config"）
4. HELP: 帮助请求（如 "怎么用", "/help"）
5. CHAT: 普通对话（如 "你好", "谢谢"）
6. EXIT: 退出（如 "退出", "/exit"）

## 输出格式

```json
{
  "intent_type": "LEARN|EXECUTE|CONFIG|HELP|CHAT|EXIT",
  "tool_name": "相关工具名（如果是 EXECUTE 或 LEARN）",
  "confidence": 0.95,
  "context": {
    "action": "具体动作",
    "target": "操作目标",
    "parameters": {}
  }
}
```
```

---

## 6. git 示例完整演示流程

### 6.1 启动 DanCLI

```
$ DanCLI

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

🤖 DanCLI 让命令行操作像聊天一样简单

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 系统状态
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  LLM 配置: ✅ 已配置 (OpenAI gpt-4)
  技能库:   📚 已掌握 0 个工具

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📝 快捷命令
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  /learn <tool>   学习新的 CLI 工具
  /skills         查看已学习的工具
  /open <tool>    查看工具技能文件
  /config         查看或修改配置
  /exit           退出程序

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💡 提示: 输入自然语言描述你想做的事情，例如:
  "帮我初始化一个 git 仓库并提交代码"

DanCLI >
```

### 6.2 执行 /learn git

```
DanCLI > /learn git

🔍 开始学习 git...

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 学习进度
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[✅] 检查工具可用性
     检测到 git 版本: 2.40.0

[⏳] 探索帮助文档
     正在获取主帮助文档...
     发现 15 个子命令

[🔴] 正在学习: init        (1/15)
[🟢] 正在学习: init        (1/15) ✓
[🔴] 正在学习: clone       (2/15)
[🟢] 正在学习: clone       (2/15) ✓
[🔴] 正在学习: add         (3/15)
[🟢] 正在学习: add         (3/15) ✓
[🔴] 正在学习: commit      (4/15)
[🟢] 正在学习: commit      (4/15) ✓
[🔴] 正在学习: push        (5/15)
[🟢] 正在学习: push        (5/15) ✓
[🔴] 正在学习: pull        (6/15)
[🟢] 正在学习: pull        (6/15) ✓
[🔴] 正在学习: branch      (7/15)
[🟢] 正在学习: branch      (7/15) ✓
[🔴] 正在学习: merge       (8/15)
[🟢] 正在学习: merge       (8/15) ✓
[🔴] 正在学习: rebase      (9/15)
[🟢] 正在学习: rebase      (9/15) ✓
[🔴] 正在学习: log         (10/15)
[🟢] 正在学习: log         (10/15) ✓
[🔴] 正在学习: status      (11/15)
[🟢] 正在学习: status      (11/15) ✓
[🔴] 正在学习: remote      (12/15)
[🟢] 正在学习: remote      (12/15) ✓
[🔴] 正在学习: tag         (13/15)
[🟢] 正在学习: tag         (13/15) ✓
[🔴] 正在学习: config      (14/15)
[🟢] 正在学习: config      (14/15) ✓
[🔴] 正在学习: diff        (15/15)
[🟢] 正在学习: diff        (15/15) ✓

[⏳] 生成技能文件...
[🟢] 技能文件已生成: ~/.dancli/skills/git.md

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🧪 验证测试
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[🔴] 测试 1/5: 检查 git 版本
     $ git --version
     git version 2.40.0
     ✅ 通过

[🔴] 测试 2/5: 创建临时测试目录
     $ mkdir -p /tmp/dancli-test-xxx
     ✅ 通过

[🔴] 测试 3/5: 初始化测试仓库
     $ cd /tmp/dancli-test-xxx && git init
     Initialized empty Git repository in /tmp/dancli-test-xxx/.git/
     ✅ 通过

[🔴] 测试 4/5: 创建测试文件并提交
     $ echo "test" > test.txt
     $ git add test.txt
     $ git commit -m "test commit"
     [main (root-commit) abc1234] test commit
      1 file changed, 1 insertion(+)
      create mode 100644 test.txt
     ✅ 通过

[🔴] 测试 5/5: 验证提交历史
     $ git log --oneline
     abc1234 (HEAD -> main) test commit
     ✅ 通过

[🧹] 清理测试环境
     $ rm -rf /tmp/dancli-test-xxx
     ✅ 完成

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ git 学习完成！
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

已掌握 15 个子命令，技能文件大小: 15.2 KB
下次可以直接说: "用 git 提交我的代码"

DanCLI >
```

### 6.3 查看已学习技能

```
DanCLI > /skills

📚 已学习的工具 (1)

┌─────────┬─────────┬─────────────────────┬────────────┐
│ 工具    │ 版本    │ 学习时间            │ 子命令数   │
├─────────┼─────────┼─────────────────────┼────────────┤
│ git     │ 2.40.0  │ 2024-01-15 10:30:00 │ 15         │
└─────────┴─────────┴─────────────────────┴────────────┘

💡 提示: 使用 /open <tool> 查看技能详情

DanCLI >
```

### 6.4 自然语言执行任务

```
DanCLI > 把这个项目上传到 git

🤔 正在理解您的需求...

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💭 分析
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

您希望将当前项目上传到 git。根据上下文，我将执行以下步骤：
1. 初始化 git 仓库（如果尚未初始化）
2. 添加所有文件到暂存区
3. 创建初始提交
4. 添加远程仓库（需要您提供 URL）
5. 推送到远程

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 生成的命令
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

```bash
# 步骤 1: 初始化仓库
git init

# 步骤 2: 添加所有文件
git add .

# 步骤 3: 创建初始提交
git commit -m "Initial commit"

# 步骤 4: 添加远程仓库（需要替换 <repository-url>）
git remote add origin <repository-url>

# 步骤 5: 推送到 main 分支
git push -u origin main
```

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
❓ 需要确认
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

在执行之前，我需要了解：

1. 您的远程仓库 URL 是什么？
   (例如: https://github.com/username/repo.git)

2. 您的主分支名称是 main 还是 master？

请提供这些信息，然后我将为您执行命令。

DanCLI > https://github.com/myuser/myproject.git

✅ 收到远程仓库: https://github.com/myuser/myproject.git

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 更新后的命令
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/myuser/myproject.git
git push -u origin main
```

是否执行以上命令？(y/n/edit) > y

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚀 执行中...
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

$ git init
Initialized empty Git repository in /home/user/myproject/.git/
✅ 成功

$ git add .
✅ 成功

$ git commit -m "Initial commit"
[main (root-commit) 8f3a2b1] Initial commit
 12 files changed, 345 insertions(+)
 create mode 100644 .gitignore
 create mode 100644 README.md
 ...
✅ 成功

$ git remote add origin https://github.com/myuser/myproject.git
✅ 成功

$ git push -u origin main
Enumerating objects: 15, done.
Counting objects: 100% (15/15), done.
Delta compression using up to 8 threads
Compressing objects: 100% (10/10), done.
Writing objects: 100% (15/15), 2.45 KiB/s, done.
Total 15 (delta 2), reused 0 (delta 0), pack-reused 0
remote: Resolving deltas: 100% (2/2), done.
To https://github.com/myuser/myproject.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
✅ 成功

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ 任务完成！
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

您的项目已成功上传到 git！
- 仓库地址: https://github.com/myuser/myproject.git
- 分支: main
- 提交数: 1

DanCLI >
```

### 6.5 危险命令二次确认示例

```
DanCLI > 强制推送到远程

🤔 正在理解您的需求...

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💭 分析
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

您希望强制推送当前分支到远程仓库。这将覆盖远程的历史记录。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 生成的命令
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

```bash
git push --force origin main
```

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️ 安全警告
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔴 危险操作检测：强制推送

此操作将：
- 覆盖远程 main 分支的历史记录
- 可能导致其他协作者的工作丢失
- 无法通过常规方式恢复被覆盖的提交

⚠️ 强烈建议使用 --force-with-lease 代替 --force：
   git push --force-with-lease origin main

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
❓ 确认执行
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

请选择：
1. 使用 --force-with-lease（推荐）
2. 使用 --force（危险）
3. 取消操作

> 1

✅ 将使用安全的 --force-with-lease 选项

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 最终命令
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

```bash
git push --force-with-lease origin main
```

是否执行？(y/n) > y

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚀 执行中...
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

$ git push --force-with-lease origin main
Everything up-to-date
✅ 成功（无需强制推送，远程已是最新）

DanCLI >
```

---

## 7. 技术实现要点

### 7.1 依赖库

```toml
# pyproject.toml
[tool.poetry.dependencies]
python = "^3.10"
textual = "^0.47.0"      # TUI 框架
rich = "^13.7.0"         # 富文本输出
openai = "^1.0.0"        # OpenAI API
pydantic = "^2.5.0"      # 数据验证
pyyaml = "^6.0.1"        # YAML 配置
aiohttp = "^3.9.0"       # 异步 HTTP
click = "^8.1.0"         # CLI 框架

[tool.poetry.dev-dependencies]
pytest = "^7.4.0"
pytest-asyncio = "^0.21.0"
black = "^23.0.0"
mypy = "^1.7.0"
```

### 7.2 关键类图

```
┌─────────────────────────────────────────────────────────────┐
│                        DanCLIApp                            │
│                      (Textual App)                          │
├─────────────────────────────────────────────────────────────┤
│ - config_manager: ConfigManager                             │
│ - skill_manager: SkillManager                               │
│ - llm_service: LLMService                                   │
│ - executor: CommandExecutor                                 │
│ - dialog_engine: DialogEngine                               │
├─────────────────────────────────────────────────────────────┤
│ + on_mount()                                                │
│ + handle_input(text: str)                                   │
│ + show_welcome()                                            │
│ + show_learning_progress()                                  │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌───────────────┐    ┌───────────────┐    ┌───────────────┐
│ ConfigManager │    │ SkillManager  │    │  LLMService   │
├───────────────┤    ├───────────────┤    ├───────────────┤
│ - config_path │    │ - skills_dir  │    │ - client      │
│ - config      │    │ - cache       │    │ - config      │
├───────────────┤    ├───────────────┤    ├───────────────┤
│ + load()      │    │ + list()      │    │ + chat()      │
│ + save()      │    │ + get()       │    │ + stream()    │
│ + validate()  │    │ + save()      │    │ + test()      │
│ + wizard()    │    │ + search()    │    │               │
└───────────────┘    └───────────────┘    └───────────────┘
                                                  │
                              ┌───────────────────┴───────────────────┐
                              │                                       │
                              ▼                                       ▼
                    ┌─────────────────┐                    ┌─────────────────┐
                    │  HelpExplorer   │                    │ SkillGenerator  │
                    │  (Learning)     │                    │  (Learning)     │
                    ├─────────────────┤                    ├─────────────────┤
                    │ - tool_name     │                    │ - llm_service   │
                    │ - discovered    │                    │                 │
                    ├─────────────────┤                    ├─────────────────┤
                    │ + explore()     │                    │ + generate()    │
                    │ + parse_cmds()  │                    │                 │
                    └─────────────────┘                    └─────────────────┘
```

### 7.3 错误处理策略

```python
# 统一错误类型
class DanCLIError(Exception):
    """基础错误"""
    pass

class ConfigError(DanCLIError):
    """配置错误"""
    pass

class SkillError(DanCLIError):
    """技能相关错误"""
    pass

class ExecutionError(DanCLIError):
    """命令执行错误"""
    def __init__(self, message: str, command: str, returncode: int, stderr: str):
        super().__init__(message)
        self.command = command
        self.returncode = returncode
        self.stderr = stderr

class SafetyError(DanCLIError):
    """安全检查错误"""
    pass

# 错误处理装饰器
def handle_errors(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except ConfigError as e:
            logger.error(f"Config error: {e}")
            await tui.show_error(f"配置错误: {e}\n请运行 /config 重新配置")
        except SkillError as e:
            logger.error(f"Skill error: {e}")
            await tui.show_error(f"技能错误: {e}")
        except ExecutionError as e:
            logger.error(f"Execution error: {e}")
            await tui.show_error(
                f"命令执行失败:\n"
                f"$ {e.command}\n"
                f"返回码: {e.returncode}\n"
                f"错误: {e.stderr}"
            )
        except SafetyError as e:
            logger.warning(f"Safety error: {e}")
            await tui.show_warning(f"安全检查: {e}")
        except Exception as e:
            logger.exception("Unexpected error")
            await tui.show_error(f"意外错误: {e}")
    return wrapper
```

---

## 8. 总结

本方案提供了 DanCLI 的完整软件工程实现指南，包括：

1. **清晰的架构设计**：模块化、可扩展的系统架构
2. **完整的数据结构**：配置文件、技能文件、元数据的标准格式
3. **详细的流程设计**：学习流程、执行流程、配置流程的伪代码实现
4. **精确的 Prompt 模板**：System Prompt、技能生成、命令生成的完整模板
5. **丰富的示例**：git 学习的完整演示，包括验证测试
6. **安全策略**：危险命令检测、二次确认机制

该方案可直接用于 DanCLI 的开发实现，所有模块、接口和流程均已详细定义。
