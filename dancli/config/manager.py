"""配置管理器"""

import json
from pathlib import Path
from typing import Optional

import yaml

from .models import AppConfig, LLMConfig


class ConfigError(Exception):
    """配置错误"""

    pass


class ConfigManager:
    """配置管理器"""

    def __init__(self, config_path: Optional[Path] = None):
        self.config_path = config_path or (Path.home() / ".dancli" / "config.yaml")
        self._config: Optional[AppConfig] = None

    def load(self) -> AppConfig:
        """加载配置"""
        if not self.config_path.exists():
            raise ConfigError(f"配置文件不存在: {self.config_path}")

        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)

            self._config = AppConfig(**data)
            self._config.ensure_directories()
            return self._config
        except yaml.YAMLError as e:
            raise ConfigError(f"配置文件格式错误: {e}")
        except Exception as e:
            raise ConfigError(f"加载配置失败: {e}")

    def save(self, config: AppConfig) -> None:
        """保存配置"""
        config.ensure_directories()

        # 将配置转换为字典，处理特殊类型
        data = self._config_to_dict(config)

        with open(self.config_path, "w", encoding="utf-8") as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True)

        self._config = config

    def _config_to_dict(self, config: AppConfig) -> dict:
        """将配置对象转换为字典"""
        return {
            "version": config.version,
            "llm": {
                "provider": config.llm.provider,
                "api_base_url": str(config.llm.api_base_url),
                "api_key": config.llm.api_key.get_secret_value(),
                "model_name": config.llm.model_name,
                "temperature": config.llm.temperature,
                "timeout": config.llm.timeout,
                "max_tokens": config.llm.max_tokens,
            },
            "data_dir": str(config.data_dir),
            "skills_dir": str(config.skills_dir),
            "history_file": str(config.history_file),
            "auto_save_history": config.auto_save_history,
            "max_history_entries": config.max_history_entries,
            "theme": config.theme,
            "security": {
                "confirm_dangerous_commands": config.security.confirm_dangerous_commands,
                "sandbox_enabled": config.security.sandbox_enabled,
                "allowed_commands": config.security.allowed_commands,
                "blocked_commands": config.security.blocked_commands,
            },
        }

    def exists(self) -> bool:
        """检查配置文件是否存在"""
        return self.config_path.exists()

    def get_config(self) -> Optional[AppConfig]:
        """获取当前配置（缓存）"""
        return self._config

    async def validate_connection(self, config: AppConfig) -> tuple[bool, str]:
        """验证 LLM 连接"""
        from ..llm.service import LLMService

        try:
            service = LLMService(config.llm)
            return await service.test_connection()
        except Exception as e:
            return False, str(e)
