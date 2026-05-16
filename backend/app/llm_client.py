import json
from typing import Any, Optional, Union, Generator, Callable
from openai import OpenAI
from openai.types.chat import ChatCompletionToolParam
from pydantic import BaseModel
import httpx


class LLMResponse(BaseModel):
    content: str
    tool_calls: Optional[list[dict]] = None
    finish_reason: str = "stop"


class LLMClient:
    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.deepseek.com/v1",
        model: str = "deepseek-chat",
        timeout: float = 120.0
    ):
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=httpx.Timeout(timeout)
        )
        self.model = model

    def chat(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        tools: Optional[list[ChatCompletionToolParam]] = None,
        tool_choice: Optional[str] = None,
        response_format: Optional[type[BaseModel]] = None,
        stream_handler: Optional[Callable[[str], None]] = None,
    ) -> LLMResponse:
        extra_kwargs = {}
        if response_format:
            extra_kwargs["response_format"] = {"type": "json_object"}

        if tools:
            extra_kwargs["tools"] = tools
            if tool_choice:
                extra_kwargs["tool_choice"] = tool_choice

        if stream_handler:
            return self._chat_stream(
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream_handler=stream_handler,
                extra_kwargs=extra_kwargs
            )

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=False,
            **extra_kwargs
        )

        choice = response.choices[0]
        content = choice.message.content or ""

        tool_calls = None
        if choice.message.tool_calls:
            tool_calls = [
                {
                    "id": tc.id,
                    "type": tc.type,
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                }
                for tc in choice.message.tool_calls
            ]

        return LLMResponse(
            content=content,
            tool_calls=tool_calls,
            finish_reason=choice.finish_reason
        )

    def _chat_stream(
        self,
        messages: list[dict],
        temperature: float,
        max_tokens: Optional[int],
        stream_handler: Callable[[str], None],
        extra_kwargs: dict
    ) -> LLMResponse:
        full_content = []
        tool_call_buffer = {}

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
            **extra_kwargs
        )

        for chunk in response:
            delta = chunk.choices[0].delta

            if delta.content:
                content_piece = delta.content
                full_content.append(content_piece)
                stream_handler(content_piece)

            if delta.tool_calls:
                for tc in delta.tool_calls:
                    if tc.index is not None:
                        if tc.index not in tool_call_buffer:
                            tool_call_buffer[tc.index] = {
                                "id": "",
                                "type": "function",
                                "function": {"name": "", "arguments": ""}
                            }
                        if tc.id:
                            tool_call_buffer[tc.index]["id"] = tc.id
                        if tc.function:
                            if tc.function.name:
                                tool_call_buffer[tc.index]["function"]["name"] = tc.function.name
                            if tc.function.arguments:
                                tool_call_buffer[tc.index]["function"]["arguments"] += tc.function.arguments

        content = "".join(full_content)
        tool_calls = list(tool_call_buffer.values()) if tool_call_buffer else None

        return LLMResponse(
            content=content,
            tool_calls=tool_calls,
            finish_reason="tool_calls" if tool_calls else "stop"
        )

    def chat_with_structured_output(
        self,
        messages: list[dict],
        response_model: type[BaseModel],
        temperature: float = 0.3,
        max_tokens: Optional[int] = None,
    ) -> BaseModel:
        response = self.chat(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            response_format=response_model
        )

        try:
            data = json.loads(response.content)
            return response_model.model_validate(data)
        except (json.JSONDecodeError, ValueError) as e:
            raise ValueError(f"Failed to parse structured output: {e}\nContent: {response.content}")

    def chat_stream_iter(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        tools: Optional[list[ChatCompletionToolParam]] = None,
    ) -> Generator[str, None, LLMResponse]:
        extra_kwargs = {}
        if tools:
            extra_kwargs["tools"] = tools

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
            **extra_kwargs
        )

        full_content = []
        tool_call_buffer = {}

        for chunk in response:
            delta = chunk.choices[0].delta

            if delta.content:
                content_piece = delta.content
                full_content.append(content_piece)
                yield content_piece

            if delta.tool_calls:
                for tc in delta.tool_calls:
                    if tc.index is not None:
                        if tc.index not in tool_call_buffer:
                            tool_call_buffer[tc.index] = {
                                "id": "",
                                "type": "function",
                                "function": {"name": "", "arguments": ""}
                            }
                        if tc.id:
                            tool_call_buffer[tc.index]["id"] = tc.id
                        if tc.function:
                            if tc.function.name:
                                tool_call_buffer[tc.index]["function"]["name"] = tc.function.name
                            if tc.function.arguments:
                                tool_call_buffer[tc.index]["function"]["arguments"] += tc.function.arguments

        content = "".join(full_content)
        tool_calls = list(tool_call_buffer.values()) if tool_call_buffer else None

        yield LLMResponse(
            content=content,
            tool_calls=tool_calls,
            finish_reason="tool_calls" if tool_calls else "stop"
        )


def get_llm_client() -> LLMClient:
    from app.config import settings
    return LLMClient(
        api_key=settings.deepseek_api_key,
        base_url=settings.deepseek_base_url,
        model=settings.deepseek_model
    )
