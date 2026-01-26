import os
import time
import httpx
from fastapi import HTTPException
from .base import SearchProvider, ProviderResult


class OpenRouterAgent(SearchProvider):
    """
    Provider that queries OpenRouter's chat completions API
    using the Nvidia Nemotron-3 Nano 30B free model.
    """

    name = "openrouter-nemotron"

    BASE_URL = "https://openrouter.ai/api/v1/chat/completions"
    MODEL = "nvidia/nemotron-3-nano-30b-a3b:free"

    def __init__(self):
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise RuntimeError("Missing OPENROUTER_API_KEY environment variable")
        self.api_key = api_key

    async def search(self, query: str) -> ProviderResult:
        start = time.time()

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": self.MODEL,
            "messages": [
                {"role": "user", "content": query}
            ],
        }

        async with httpx.AsyncClient(timeout=15) as client:
            try:
                response = await client.post(self.BASE_URL, json=payload, headers=headers)
                response.raise_for_status()
                data = response.json()
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"OpenRouter error: {str(e)}")

        try:
            choice = data["choices"][0]
            message = choice["message"]
            answer = message["content"]
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Unexpected OpenRouter response format: {str(e)}"
            )

        latency = int((time.time() - start) * 1000)

        return {
            "provider_name": self.name,
            "answer": answer,
            "latency_ms": latency,
        }
