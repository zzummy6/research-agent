import json
from typing import Optional, Callable
from app.agents.base import AgentBase
from app.schemas.schemas import Evidence


TOOLS_DEFINITION = []


class WriterAgent(AgentBase):
    def __init__(self, **kwargs):
        super().__init__(
            name="WriterAgent",
            role="行业报告撰写专家",
            goal="根据提供的大纲和素材，撰写专业的行业研究报告章节",
            **kwargs
        )

    def write_chapter(
        self,
        chapter_title: str,
        chapter_desc: str,
        evidence_list: list[Evidence],
        analysis: dict = None,
        stream_handler: Optional[Callable[[str], None]] = None
    ) -> str:
        evidence_context = "\n\n".join([
            f"【来源{idx + 1}: {e.source_title}】\n{e.content}\n"
            for idx, e in enumerate(evidence_list[:8])
        ]) if evidence_list else "（暂无参考资料）"

        analysis_text = ""
        if analysis:
            analysis_text = f"""
参考分析结果:
- 关键发现: {', '.join(analysis.get('key_findings', []))}
- 数据点: {', '.join(analysis.get('data_points', []))}
- 趋势: {', '.join(analysis.get('trends', []))}
"""

        prompt = f"""请撰写行业研究报告的「{chapter_title}」章节。

{'-' * 50}
【章节要求】
标题: {chapter_title}
描述: {chapter_desc}

【参考信息】
{evidence_context}
{analysis_text}
{'-' * 50}

撰写要求:
1. 字数要求: 800-1500字
2. 结构要求: 包含引言、正文、小结三部分
3. 内容要求:
   - 引用参考来源的数据和观点
   - 逻辑清晰，论证充分
   - 使用专业但易懂的语言
4. 格式要求:
   - 使用Markdown格式
   - 适当使用 ## 标题、**加粗**、列表等格式
   - 保持段落之间的连贯性

请直接输出章节内容，不要包含其他说明文字。"""

        messages = [{"role": "user", "content": prompt}]

        if stream_handler:
            return self.chat(messages, temperature=0.7, stream_handler=stream_handler)
        else:
            return self.chat(messages, temperature=0.7)

    def write_with_guidance(
        self,
        chapter_title: str,
        chapter_desc: str,
        key_points: list[str],
        evidence_list: list[Evidence],
        stream_handler: Optional[Callable[[str], None]] = None
    ) -> str:
        evidence_context = "\n\n".join([
            f"【{e.source_title}】\n{e.content}\n"
            for e in evidence_list[:5]
        ]) if evidence_list else "（暂无参考资料）"

        prompt = f"""请撰写「{chapter_title}」章节。

本章重点:
{chr(10).join(f"- {p}" for p in key_points)}

参考信息:
{evidence_context}

请撰写800-1200字的专业章节内容，使用Markdown格式。"""

        messages = [{"role": "user", "content": prompt}]
        return self.chat(messages, temperature=0.7, stream_handler=stream_handler)

    def revise_chapter(
        self,
        original_content: str,
        review_feedback: str,
        stream_handler: Optional[Callable[[str], None]] = None
    ) -> str:
        prompt = f"""请根据审查意见修改以下章节内容。

【原始内容】
{original_content}

【审查意见】
{review_feedback}

请基于审查意见，对内容进行修改完善。保持原意，提升质量。
直接输出修改后的内容。"""

        messages = [{"role": "user", "content": prompt}]
        return self.chat(messages, temperature=0.7, stream_handler=stream_handler)
