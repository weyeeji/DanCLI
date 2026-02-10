# Git 技能文件

## 元数据
- **工具**: git
- **版本**: 2.40.0
- **学习时间**: 2024-01-15T10:30:00Z
- **子命令数**: 15

---

## 1. 工具简介

Git 是一个免费开源的分布式版本控制系统，旨在快速高效地处理从小型到大型项目的所有内容。

Git 易于学习，占用空间小，性能快如闪电。它超越了 Subversion、CVS、Perforce 和 ClearCase 等 SCM 工具，具有廉价的本地分支、方便的暂存区域和多个工作流等功能。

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

### 3.4 从远程仓库工作

```bash
# 克隆仓库
git clone https://github.com/user/repo.git

# 获取最新变更
git pull origin main

# 推送本地提交
git push -u origin main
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
