import json
from typing import Optional
from app.agents.base import AgentBase
from app.tools.web_search import search_web, SearchResult


TOOLS_DEFINITION = [
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "Search the web for information about a query. Returns a list of search results with URLs, titles, and snippets.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query"
                    },
                    "num_results": {
                        "type": "integer",
                        "description": "Number of results to return (default: 10)"
                    }
                },
                "required": ["query"]
            }
        }
    }
]


class SearchAgent(AgentBase):
    def __init__(self, **kwargs):
        super().__init__(
            name="SearchAgent",
            role="信息检索专家",
            goal="根据关键词搜索相关信息，返回高质量的搜索结果",
            tools=TOOLS_DEFINITION,
            **kwargs
        )

    def search(self, query: str, num_results: int = 10) -> list[SearchResult]:
        self.log(f"Searching for: {query}")

        try:
            results = search_web(query, num_results)
            self.log(f"Found {len(results)} results")
            return results
        except Exception as e:
            self.log(f"Search error: {e}")
            return []

    def batch_search(self, queries: list[str], num_results: int = 5) -> dict[str, list[SearchResult]]:
        all_results = {}

        for query in queries:
            self.log(f"Searching: {query}")
            results = self.search(query, num_results)
            all_results[query] = results

        return all_results

    def search_with_expansion(self, base_query: str, related_terms: list[str] = None) -> list[SearchResult]:
        all_results = {}
        queries_to_search = [base_query]

        if related_terms:
            queries_to_search.extend(related_terms)

        queries_to_search = list(set(queries_to_search))[:10]

        for query in queries_to_search:
            results = self.search(query, num_results=5)
            for r in results:
                if r.url not in [item.url for item in all_results.get(query, [])]:
                    if query not in all_results:
                        all_results[query] = []
                    all_results[query].append(r)

        combined = []
        for results in all_results.values():
            combined.extend(results)

        seen_urls = set()
        unique_results = []
        for r in combined:
            if r.url not in seen_urls:
                seen_urls.add(r.url)
                unique_results.append(r)

        return unique_results[:20]
