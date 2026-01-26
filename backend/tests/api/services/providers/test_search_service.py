import pytest
import asyncio

from app.services.providers.search_service import SearchService
from app.services.providers.base import ProviderResult, SearchProvider


class SuccessProvider(SearchProvider):
    name = "success"

    async def search(self, query: str) -> ProviderResult:
        return {
            "provider_name": self.name,
            "answer": f"Success: {query}",
            "latency_ms": 5,
        }


class FailProvider(SearchProvider):
    name = "fail"

    async def search(self, query: str):
        raise RuntimeError("fail")


class TimeoutProvider(SearchProvider):
    name = "timeout"

    async def search(self, query: str):
        await asyncio.sleep(1)
        raise TimeoutError()


@pytest.mark.asyncio
async def test_success():
    service = SearchService([SuccessProvider()])
    res = await service.search("hello")
    assert res["result"].startswith("Success")
    assert res["meta"]["agentsUsed"] == ["success"]


@pytest.mark.asyncio
async def test_partial_failure():
    service = SearchService([SuccessProvider(), FailProvider()])
    res = await service.search("hello")
    assert res["meta"]["degraded"] is True
    assert "fail" in res["meta"]["agentsFailed"]


@pytest.mark.asyncio
async def test_all_fail():
    service = SearchService([FailProvider(), TimeoutProvider()], timeout_ms=10)
    res = await service.search("hello")
    assert res["result"] is None
    assert len(res["meta"]["agentsUsed"]) == 0
    assert len(res["meta"]["agentsFailed"]) == 2
