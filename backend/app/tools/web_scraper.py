import trafilatura
import requests
from bs4 import BeautifulSoup
from typing import Optional
from pydantic import BaseModel


class CleanPage(BaseModel):
    url: str
    title: str
    content: str
    author: Optional[str] = None
    publish_date: Optional[str] = None


def fetch_webpage(url: str, timeout: int = 30) -> CleanPage:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    try:
        downloaded = trafilatura.fetch_url(url)

        if downloaded:
            content = trafilatura.extract(downloaded)
            metadata = trafilatura.extract_metadata(downloaded)

            title = metadata.title if metadata and metadata.title else url
            author = metadata.author if metadata and hasattr(metadata, 'author') else None
            publish_date = None
            if metadata and hasattr(metadata, 'date'):
                publish_date = str(metadata.date) if metadata.date else None

            return CleanPage(
                url=url,
                title=title or "Untitled",
                content=content or "",
                author=author,
                publish_date=publish_date
            )
    except Exception as e:
        pass

    try:
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()

        content_type = response.headers.get("content-type", "")

        if "html" in content_type or not content_type:
            soup = BeautifulSoup(response.text, "html.parser")

            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()

            title = soup.title.string if soup.title else url

            main_content = soup.find("main") or soup.find("article") or soup.find("div", class_=lambda x: x and ("content" in x.lower() or "article" in x.lower())) or soup.body

            if main_content:
                text = main_content.get_text(separator="\n", strip=True)
                text = "\n".join(line for line in text.split("\n") if line.strip())
            else:
                text = soup.get_text(separator="\n", strip=True)

            return CleanPage(
                url=url,
                title=title or "Untitled",
                content=text[:10000],
                author=None,
                publish_date=None
            )
        else:
            return CleanPage(
                url=url,
                title=url.split("/")[-1],
                content=response.text[:10000],
                author=None,
                publish_date=None
            )

    except Exception as e:
        return CleanPage(
            url=url,
            title="Error",
            content=f"Failed to fetch: {str(e)}",
            author=None,
            publish_date=None
        )


def extract_main_content(html: str, url: str) -> CleanPage:
    soup = BeautifulSoup(html, "html.parser")

    for script in soup(["script", "style", "nav", "footer", "header", "aside"]):
        script.decompose()

    title = soup.title.string if soup.title else url

    main_content = soup.find("main") or soup.find("article") or soup.find("div", id="content") or soup.find("div", class_=lambda x: x and "content" in str(x).lower())

    if main_content:
        paragraphs = main_content.find_all("p")
        content = "\n\n".join(p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True))
    else:
        paragraphs = soup.find_all("p")
        content = "\n\n".join(p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True))

    return CleanPage(
        url=url,
        title=title or "Untitled",
        content=content[:50000],
        author=None,
        publish_date=None
    )
