"""配置数据模型"""

from pathlib import Path
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, SecretStr, field_validator


class LLMConfig(BaseModel):
    """LLM 配置模型"""

    model_config = ConfigDict(protected_namespaces=())

    provider: str = Field(default="openai", description="LLM 提供商")
    api_base_url: HttpUrl = Field(description="API 基础 URL")
    api_key: SecretStr = Field(description="API 密钥")
    model_name: str = Field(description="模型名称")
    temperature: float = Field(default=0.3, ge=0.0, le=2.0)
    timeout: int = Field(default=120, ge=1)
    max_tokens: int = Field(default=4096, ge=1)


class SecurityConfig(BaseModel):
    """安全配置模型"""

    confirm_dangerous_commands: bool = True
    sandbox_enabled: bool = False
    allowed_commands: list[str] = Field(default_factory=list)
    blocked_commands: list[str] = Field(default_factory=list)


class AppConfig(BaseModel):
    """应用配置模型"""

    version: str = "1.0"
    llm: LLMConfig
    data_dir: Path = Field(default=Path.home() / ".dancli")
    skills_dir: Path = Field(default=Path.home() / ".dancli" / "skills")
    history_file: Path = Field(default=Path.home() / ".dancli" / "history.json")
    auto_save_history: bool = True
    max_history_entries: int = 1000
    theme: str = "dark"
    security: SecurityConfig = Field(default_factory=SecurityConfig)

    @field_validator("data_dir", "skills_dir", "history_file", mode="before")
    def expand_path(cls, v):
        if isinstance(v, str):
            return Path(v).expanduser()
        return v

    def ensure_directories(self) -> None:
        """确保所需目录存在"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.skills_dir.mkdir(parents=True, exist_ok=True)

    @property
    def config_file(self) -> Path:
        """配置文件路径"""
        return self.data_dir / "config.yaml"
