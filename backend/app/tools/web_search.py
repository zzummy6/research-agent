import requests
from typing import Optional
from pydantic import BaseModel


class SearchResult(BaseModel):
    url: str
    title: str
    snippet: str


def search_web(query: str, num_results: int = 10) -> list[SearchResult]:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    search_url = f"https://www.google.com/search?q={requests.utils.quote(query)}&num={num_results}"

    try:
        response = requests.get(search_url, headers=headers, timeout=10)
        response.raise_for_status()

        from bs4 import BeautifulSoup
        soup = BeautifulSoup(response.text, "html.parser")

        results = []
        for item in soup.select("div.g"):
            title_elem = item.select_one("h3")
            link_elem = item.select_one("a")
            snippet_elem = item.select_one("div[data-sncf]")

            if title_elem and link_elem:
                url = link_elem.get("href", "")
                if url.startswith("/url?q="):
                    url = url[7:]
                if "google.com" not in url:
                    results.append(SearchResult(
                        url=url,
                        title=title_elem.text,
                        snippet=snippet_elem.text if snippet_elem else ""
                    ))

        return results[:num_results] if results else _fallback_search(query)

    except Exception as e:
        return _fallback_search(query)


def _fallback_search(query: str) -> list[SearchResult]:
    try:
        import subprocess
        encoded_query = requests.utils.quote(query)
        cmd = [
            "python", "-c",
            f"import requests; r = requests.get('https://duckduckgo.com/html/?q={encoded_query}', timeout=10); print(r.text[:5000])"
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)

        if result.returncode == 0 and result.stdout:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(result.stdout, "html.parser")
            results = []
            for item in soup.select("div.result"):
                title_elem = item.select_one("a.result__a")
                snippet_elem = item.select_one("a.result__snippet")
                if title_elem:
                    results.append(SearchResult(
                        url=title_elem.get("href", ""),
                        title=title_elem.text,
                        snippet=snippet_elem.text if snippet_elem else ""
                    ))
            return results[:10]
    except Exception:
        pass

    return [SearchResult(
        url=f"https://www.bing.com/search?q={requests.utils.quote(query)}",
        title=f"Search: {query}",
        snippet="Please search manually"
    )]
