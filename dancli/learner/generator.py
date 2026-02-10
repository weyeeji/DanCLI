"""技能文件生成器"""

import json
from datetime import datetime

from ..llm.prompts import PromptTemplate
from ..llm.service import LLMService
from ..skills.models import Skill, SkillMetadata


class SkillGenerator:
    """技能文件生成器"""

    def __init__(self, llm_service: LLMService):
        self.llm = llm_service

    async def generate(
        self, tool_name: str, version: str | None, help_docs: dict[str, str]
    ) -> Skill:
        """生成结构化 Markdown 技能文件"""

        # 准备 help 文档文本（限制命令数量以控制 token 使用）
        help_texts = []
        # 只取前 15 个命令，避免超出上下文限制
        limited_docs = dict(list(help_docs.items())[:15])
        for cmd, text in limited_docs.items():
            # 每个命令的帮助文本也截断
            truncated_text = text[:2000] if len(text) > 2000 else text
            help_texts.append(f"### {cmd}\n\n{truncated_text}\n")

        help_docs_str = "\n".join(help_texts)

        # 截断过长的文档
        if len(help_docs_str) > 15000:
            help_docs_str = help_docs_str[:15000] + "\n\n... (truncated)"

        # 构建 prompt
        prompt = PromptTemplate.SKILL_GENERATION_PROMPT.format(
            tool_name=tool_name,
            version=version or "unknown",
            help_docs=help_docs_str,
        )

        # 调用 LLM 生成 Markdown
        messages = [
            {"role": "system", "content": "You are a technical documentation expert."},
            {"role": "user", "content": prompt},
        ]

        markdown_content = await self.llm.chat(messages, max_tokens=8000)

        # 提取子命令列表
        subcommands = list(help_docs.keys())
        subcommands = [c for c in subcommands if c != "main"]

        # 创建元数据
        metadata = SkillMetadata(
            tool_name=tool_name,
            version=version,
            learned_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            subcommands=subcommands,
            total_commands=len(subcommands),
        )

        return Skill(
            metadata=metadata,
            markdown_content=markdown_content,
        )
