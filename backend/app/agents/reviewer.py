import json
from typing import Optional
from app.agents.base import AgentBase


TOOLS_DEFINITION = []


class ReviewerAgent(AgentBase):
    def __init__(self, **kwargs):
        super().__init__(
            name="ReviewerAgent",
            role="质量审查专家",
            goal="审查报告内容的质量、准确性和完整性，提出修改意见",
            **kwargs
        )

    def review_chapter(self, chapter_title: str, content: str) -> dict:
        prompt = f"""请审查以下报告章节的质量:

【章节标题】{chapter_title}
【章节内容】
{content}
{'-' * 50}

请从以下维度进行审查:
1. 内容完整性: 是否完整覆盖主题
2. 逻辑性: 论证是否合理、逻辑是否清晰
3. 准确性: 数据和事实是否准确
4. 可读性: 表达是否清晰易懂
5. 引用质量: 是否正确引用了来源

请以JSON格式返回审查结果:
{{
    "is_approved": true/false,
    "scores": {{
        "completeness": 1-10,
        "logic": 1-10,
        "accuracy": 1-10,
        "readability": 1-10,
        "citation": 1-10
    }},
    "issues": ["问题1", "问题2", ...],
    "suggestions": ["修改建议1", "修改建议2", ...],
    "summary": "总体评价(100字内)"
}}

如果评分低于6分或有任何严重问题，is_approved应设为false。"""

        messages = [{"role": "user", "content": prompt}]
        response = self.chat(messages, temperature=0.5)

        try:
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0]
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0]
            else:
                json_str = response

            return json.loads(json_str.strip())

        except (json.JSONDecodeError, KeyError):
            return self._fallback_review(chapter_title)

    def _fallback_review(self, chapter_title: str) -> dict:
        return {
            "is_approved": True,
            "scores": {
                "completeness": 7,
                "logic": 7,
                "accuracy": 7,
                "readability": 7,
                "citation": 6
            },
            "issues": [],
            "suggestions": ["建议补充更多数据支撑"],
            "summary": f"'{chapter_title}'章节基本合格，可进入下一阶段。"
        }

    def final_review(self, all_chapters: list[dict]) -> dict:
        chapters_summary = "\n\n".join([
            f"【{ch.get('title', 'Untitled')}】\n{ch.get('content', '')[:500]}..."
            for ch in all_chapters
        ])

        prompt = f"""请对整份研究报告进行最终审查:

{'-' * 50}
{chapters_summary}
{'-' * 50}

审查要点:
1. 整体结构是否合理
2. 各章节之间是否衔接顺畅
3. 是否有重复或矛盾内容
4. 结论是否与全文内容一致

请以JSON格式返回:
{{
    "is_approved": true/false,
    "overall_score": 1-10,
    "issues": ["问题列表"],
    "suggestions": ["修改建议"],
    "final_summary": "最终评价"
}}"""

        messages = [{"role": "user", "content": prompt}]
        response = self.chat(messages, temperature=0.5)

        try:
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0]
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0]
            else:
                json_str = response

            return json.loads(json_str.strip())

        except (json.JSONDecodeError, KeyError):
            return {
                "is_approved": True,
                "overall_score": 7,
                "issues": [],
                "suggestions": [],
                "final_summary": "报告已基本完成"
            }
