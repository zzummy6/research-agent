import json
from typing import Optional
from pydantic import BaseModel
from app.agents.base import AgentBase
from app.schemas.schemas import ChapterOutline, PlanResponse


class OutlineSchema(BaseModel):
    outline: list[dict]
    search_queries: list[str]


TOOLS_DEFINITION = []


class PlannerAgent(AgentBase):
    def __init__(self, **kwargs):
        super().__init__(
            name="PlannerAgent",
            role="研究规划专家",
            goal="根据用户输入的研究主题，制定详细的章节大纲和搜索策略",
            **kwargs
        )

    def create_plan(self, topic: str, requirements: Optional[str] = None) -> PlanResponse:
        user_message = f"""请为以下研究主题制定详细的研究计划:

主题: {topic}
{'-' * 50}
{f"用户补充要求: {requirements}" if requirements else ""}

请制定:
1. 报告章节结构（5-8章，包含章节标题和简短描述）
2. 针对每个章节的搜索关键词/查询语句

请以JSON格式返回:
{{
    "outline": [
        {{"title": "章节标题", "description": "章节描述", "keywords": ["关键词1", "关键词2"]}}
    ],
    "search_queries": ["搜索查询1", "搜索查询2", ...]
}}

请确保:
- 章节结构逻辑清晰，层层递进
- 每个章节有2-3个搜索关键词
- 搜索查询覆盖主题的各个方面"""

        messages = [{"role": "user", "content": user_message}]
        response = self.chat(messages, temperature=0.7)

        try:
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0]
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0]
            else:
                json_str = response

            data = json.loads(json_str.strip())

            outline = [
                ChapterOutline(
                    title=item["title"],
                    description=item.get("description", ""),
                    keywords=item.get("keywords", [])
                )
                for item in data.get("outline", [])
            ]

            return PlanResponse(
                outline=outline,
                search_queries=data.get("search_queries", [])
            )

        except (json.JSONDecodeError, KeyError) as e:
            return self._fallback_plan(topic)

    def _fallback_plan(self, topic: str) -> PlanResponse:
        return PlanResponse(
            outline=[
                ChapterOutline(
                    title="一、行业概述",
                    description="介绍行业基本情况和发展历程",
                    keywords=[f"{topic}行业概述", f"{topic}发展历程", "行业定义"]
                ),
                ChapterOutline(
                    title="二、市场现状分析",
                    description="分析当前市场规模、竞争格局",
                    keywords=[f"{topic}市场规模", f"{topic}市场分析", "竞争格局"]
                ),
                ChapterOutline(
                    title="三、产业链分析",
                    description="梳理产业链结构和各环节价值",
                    keywords=[f"{topic}产业链", "上下游分析", "价值链"]
                ),
                ChapterOutline(
                    title="四、发展趋势与机遇",
                    description="展望行业发展趋势和投资机会",
                    keywords=[f"{topic}发展趋势", f"{topic}投资机会", "未来展望"]
                ),
                ChapterOutline(
                    title="五、典型企业案例",
                    description="分析行业内代表性企业",
                    keywords=[f"{topic}龙头企业", "典型案例", "商业模式"]
                ),
                ChapterOutline(
                    title="六、风险与挑战",
                    description="分析行业面临的主要风险",
                    keywords=[f"{topic}行业风险", "面临挑战", "不确定性"]
                ),
                ChapterOutline(
                    title="七、结论与建议",
                    description="总结研究结论并提出建议",
                    keywords=[f"{topic}结论", "投资建议", "总结"]
                )
            ],
            search_queries=[
                f"{topic}行业报告",
                f"{topic}市场分析",
                f"{topic}产业链",
                f"{topic}发展趋势",
                f"{topic}龙头企业",
                f"{topic}政策",
                f"{topic}竞争格局"
            ]
        )
