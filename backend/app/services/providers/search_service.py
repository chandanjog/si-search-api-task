import asyncio
import time
from typing import List, Optional

from app.services.providers.base import SearchProvider, ProviderResult


class SearchService:
    def __init__(self, providers: List[SearchProvider], timeout_ms: int = 6000):
        self.providers = providers
        self.timeout_ms = timeout_ms

    async def search(self, query: str) -> ProviderResult:
        start = time.time()

        results: List[ProviderResult] = []
        agents_used = []
        agents_failed = []

        async def run_provider(provider: SearchProvider):
            try:
                res = await asyncio.wait_for(
                    provider.search(query),
                    timeout=self.timeout_ms / 1000,
                )
                results.append(res)
                agents_used.append(provider.name)
            except Exception as e:
                tag = (
                    f"{provider.name}_timeout"
                    if isinstance(e, asyncio.TimeoutError)
                    else provider.name
                )
                agents_failed.append(tag)

        await asyncio.gather(*(run_provider(p) for p in self.providers))

        aggregated = self.aggregate(results)

        return {
            "query": query,
            "result": aggregated,
            "meta": {
                "agentsUsed": agents_used,
                "agentsFailed": agents_failed,
                "degraded": len(agents_failed) > 0,
                "latencyMs": int((time.time() - start) * 1000),
            },
        }

    def aggregate(self, results: List[ProviderResult]) -> Optional[str]:
        if not results:
            return None
        return max(results, key=lambda r: len(r["answer"]))["answer"]
