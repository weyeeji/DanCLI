"""LLM 服务"""

import asyncio
from typing import Any, AsyncIterator

import openai

from ..config.models import LLMConfig


class LLMService:
    """LLM 服务"""

    def __init__(self, config: LLMConfig):
        self.config = config
        self.client = openai.AsyncOpenAI(
            base_url=str(config.api_base_url),
            api_key=config.api_key.get_secret_value(),
            timeout=config.timeout,
            max_retries=2,
        )

    async def chat(
        self,
        messages: list[dict[str, str]],
        temperature: float | None = None,
        max_tokens: int | None = None,
        **kwargs: Any,
    ) -> str:
        """发送聊天请求"""
        response = await self.client.chat.completions.create(
            model=self.config.model_name,
            messages=messages,  # type: ignore
            temperature=temperature or self.config.temperature,
            max_tokens=max_tokens or self.config.max_tokens,
            **kwargs,
        )
        return response.choices[0].message.content or ""

    async def stream_chat(
        self,
        messages: list[dict[str, str]],
        temperature: float | None = None,
        max_tokens: int | None = None,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        """流式聊天请求"""
        stream = await self.client.chat.completions.create(
            model=self.config.model_name,
            messages=messages,  # type: ignore
            temperature=temperature or self.config.temperature,
            max_tokens=max_tokens or self.config.max_tokens,
            stream=True,
            **kwargs,
        )

        async for chunk in stream:
            content = chunk.choices[0].delta.content
            if content:
                yield content

    async def test_connection(self) -> tuple[bool, str]:
        """测试连接"""
        try:
            response = await self.client.chat.completions.create(
                model=self.config.model_name,
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=5,
            )
            if response.choices[0].message.content:
                return True, "连接成功"
            return False, "响应为空"
        except openai.AuthenticationError as e:
            return False, f"认证失败: {e}"
        except openai.APIConnectionError as e:
            return False, f"连接失败: {e}"
        except Exception as e:
            return False, f"测试失败: {e}"
