import json
from typing import Optional
from app.agents.base import AgentBase
from app.schemas.schemas import Evidence


TOOLS_DEFINITION = []


class AnalystAgent(AgentBase):
    def __init__(self, **kwargs):
        super().__init__(
            name="AnalystAgent",
            role="行业分析专家",
            goal="分析检索到的信息，提炼关键洞察和数据",
            **kwargs
        )

    def analyze_evidence(
        self,
        chapter_title: str,
        chapter_desc: str,
        evidence_list: list[Evidence]
    ) -> dict:
        if not evidence_list:
            return {
                "key_findings": [],
                "data_points": [],
                "trends": [],
                "summary": "暂无足够证据进行分析"
            }

        evidence_text = "\n\n".join([
            f"【来源{idx + 1}】{e.source_title}\n{e.content}"
            for idx, e in enumerate(evidence_list)
        ])

        prompt = f"""请分析以下关于「{chapter_title}」章节的参考资料，提炼关键洞察:

章节主题: {chapter_title}
章节描述: {chapter_desc}

参考资料:
{evidence_text}

{'-' * 50}
请以JSON格式返回分析结果:
{{
    "key_findings": ["关键发现1", "关键发现2", ...],
    "data_points": ["数据点1(如: 市场规模X亿元)", "数据点2", ...],
    "trends": ["趋势1", "趋势2", ...],
    "summary": "本章节分析小结(200字内)"
}}

请确保分析基于提供的证据，客观准确。"""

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

        except (json.JSONDecodeError, KeyError) as e:
            return self._fallback_analysis(chapter_title, evidence_list)

    def _fallback_analysis(self, chapter_title: str, evidence_list: list[Evidence]) -> dict:
        return {
            "key_findings": [f"基于{len(evidence_list)}个来源的综合分析"],
            "data_points": [],
            "trends": [],
            "summary": f"根据现有资料，{chapter_title}相关分析正在进行中。"
        }

    def compare_sources(self, evidence_list: list[Evidence]) -> dict:
        if len(evidence_list) < 2:
            return {"comparison": "证据不足，无法进行比较分析"}

        sources = [e.source_title for e in evidence_list]
        consensus_points = []
        conflicting_points = []

        content_set = set()
        for e in evidence_list:
            key_phrase = e.content[:50]
            if key_phrase in content_set:
                continue
            content_set.add(key_phrase)

        return {
            "sources_reviewed": sources,
            "consensus_points": consensus_points,
            "conflicting_points": conflicting_points,
            "conclusion": f"共分析了{len(sources)}个来源的内容"
        }
