"""技能数据模型"""

from datetime import datetime
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field


class SkillMetadata(BaseModel):
    """技能元数据"""

    tool_name: str = Field(description="工具名称")
    version: Optional[str] = Field(default=None, description="工具版本")
    learned_at: datetime = Field(default_factory=datetime.utcnow, description="学习时间")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="更新时间")
    subcommands: list[str] = Field(default_factory=list, description="子命令列表")
    total_commands: int = Field(default=0, description="命令总数")
    file_size: int = Field(default=0, description="文件大小（字节）")


class Skill:
    """技能对象"""

    def __init__(
        self,
        metadata: SkillMetadata,
        markdown_content: str,
        file_path: Optional[Path] = None,
    ):
        self.metadata = metadata
        self.markdown_content = markdown_content
        self.file_path = file_path

    def __repr__(self) -> str:
        return f"Skill({self.metadata.tool_name}, {len(self.metadata.subcommands)} commands)"
