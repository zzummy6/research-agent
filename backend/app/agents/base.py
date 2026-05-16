from abc import ABC, abstractmethod
from typing import Any, Optional, Callable
from app.llm_client import LLMClient, get_llm_client
from app.config import settings


class AgentBase(ABC):
    def __init__(
        self,
        name: str,
        role: str,
        goal: str,
        llm_client: Optional[LLMClient] = None,
        verbose: bool = True
    ):
        self.name = name
        self.role = role
        self.goal = goal
        self.llm = llm_client or get_llm_client()
        self.verbose = verbose
        self.system_prompt = self._build_system_prompt()

    def _build_system_prompt(self) -> str:
        return f"""你是 {self.name}（{self.role}）。

目标: {self.goal}

你需要:
1. 理解用户需求
2. 分析当前任务
3. 制定执行计划
4. 逐步完成任务
5. 返回结构化结果

始终保持专业、严谨的工作态度，确保输出质量。"""

    def chat(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        stream_handler: Optional[Callable[[str], None]] = None
    ) -> str:
        full_messages = [{"role": "system", "content": self.system_prompt}] + messages

        if self.verbose:
            print(f"\n[{self.name}] Sending request...")

        response = self.llm.chat(
            messages=full_messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream_handler=stream_handler
        )

        if self.verbose:
            print(f"[{self.name}] Response received: {response.content[:100]}...")

        return response.content

    def chat_with_tools(
        self,
        messages: list[dict],
        tools: list[dict],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> tuple[str, Optional[list[dict]]]:
        full_messages = [{"role": "system", "content": self.system_prompt}] + messages

        if self.verbose:
            print(f"\n[{self.name}] Sending request with tools...")

        response = self.llm.chat(
            messages=full_messages,
            temperature=temperature,
            max_tokens=max_tokens,
            tools=tools
        )

        return response.content, response.tool_calls

    def log(self, message: str):
        if self.verbose:
            print(f"[{self.name}] {message}")


class ToolEnabledAgent(AgentBase):
    def __init__(self, name: str, role: str, goal: str, tools: list[dict], **kwargs):
        super().__init__(name, role, goal, **kwargs)
        self.tools = tools
        self.system_prompt = self._build_system_prompt_with_tools()

    def _build_system_prompt_with_tools(self) -> str:
        tools_desc = "\n".join([
            f"- {t['function']['name']}: {t['function']['description']}"
            for t in self.tools
        ])
        return f"""你是 {self.name}（{self.role}）。

目标: {self.goal}

你可以通过调用以下工具来完成任务:

{tools_desc}

使用工具的方法:
当需要使用工具时，在回复中包含 tool_calls。
每个工具调用必须包含 name 和 arguments。

工作流程:
1. 理解任务需求
2. 判断是否需要调用工具
3. 如需工具，生成适当的 tool_calls
4. 根据工具返回结果继续执行
5. 最终返回自然语言回答"""
