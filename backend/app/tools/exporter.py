import os
import markdown
from datetime import datetime
from typing import Optional
from app.schemas.schemas import ExportResult


def export_report(
    markdown_text: str,
    title: str,
    task_id: int,
    format: str = "markdown"
) -> ExportResult:
    output_dir = f"data/exports/{task_id}"
    os.makedirs(output_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_title = "".join(c for c in title if c.isalnum() or c in " -_").strip()[:50]

    if format == "markdown":
        file_name = f"{safe_title}_{timestamp}.md"
        file_path = os.path.join(output_dir, file_name)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(f"# {title}\n\n")
            f.write(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write("---\n\n")
            f.write(markdown_text)
        return ExportResult(file_path=file_path, format="markdown")

    elif format == "html":
        file_name = f"{safe_title}_{timestamp}.html"
        file_path = os.path.join(output_dir, file_name)
        md = markdown.Markdown(extensions=["tables", "fenced_code", "toc"])
        html_content = md.convert(markdown_text)

        full_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            max-width: 900px;
            margin: 0 auto;
            padding: 40px 20px;
            line-height: 1.8;
            color: #333;
        }}
        h1, h2, h3 {{ color: #1a1a1a; margin-top: 1.5em; }}
        h1 {{ border-bottom: 3px solid #1890ff; padding-bottom: 0.3em; }}
        h2 {{ border-bottom: 1px solid #e8e8e8; padding-bottom: 0.2em; }}
        code {{ background: #f5f5f5; padding: 0.2em 0.4em; border-radius: 3px; }}
        pre {{ background: #f5f5f5; padding: 1em; border-radius: 5px; overflow-x: auto; }}
        blockquote {{ border-left: 4px solid #1890ff; margin: 1em 0; padding: 0.5em 1em; background: #f0f9ff; }}
        table {{ border-collapse: collapse; width: 100%; margin: 1em 0; }}
        th, td {{ border: 1px solid #ddd; padding: 8px 12px; text-align: left; }}
        th {{ background: #f5f5f5; }}
        .metadata {{ color: #888; font-size: 0.9em; margin-bottom: 2em; }}
        .toc {{ background: #f9f9f9; padding: 1em; border-radius: 5px; margin: 1em 0; }}
    </style>
</head>
<body>
    <h1>{title}</h1>
    <div class="metadata">生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
    <hr>
    {html_content}
</body>
</html>"""
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(full_html)
        return ExportResult(file_path=file_path, format="html")

    else:
        raise ValueError(f"Unsupported format: {format}")


def generate_markdown_report(sections: list[dict], topic: str) -> str:
    md_lines = [f"# {topic}\n"]

    for section in sections:
        md_lines.append(f"\n## {section.get('title', 'Untitled')}\n")
        md_lines.append(f"{section.get('content', '')}\n")

        sources = section.get('sources', [])
        if sources:
            md_lines.append("\n**参考来源:**\n")
            for src in sources[:5]:
                url = src.get('url', '')
                title = src.get('title', 'Source')
                md_lines.append(f"- [{title}]({url})\n")

    return "".join(md_lines)
