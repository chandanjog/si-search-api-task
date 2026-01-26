from abc import ABC, abstractmethod
from typing import TypedDict


class ProviderResult(TypedDict):
    provider_name: str
    answer: str
    latency_ms: int


class SearchProvider(ABC):
    name: str

    @abstractmethod
    async def search(self, query: str) -> ProviderResult:
        ...
