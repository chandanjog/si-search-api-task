import os
import time
import httpx
from fastapi import HTTPException

from .base import SearchProvider, ProviderResult


class HuggingFaceAgent(SearchProvider):
    """
    Provider that queries HuggingFace's Chat Completions API
    using the Qwen/Qwen3-32B:groq model.
    """

    name = "huggingface-qwen"

    BASE_URL = "https://router.huggingface.co/v1/chat/completions"
    MODEL = "Qwen/Qwen3-32B:groq"

    def __init__(self):
        api_key = os.getenv("HF_API_KEY")
        if not api_key:
            raise RuntimeError("Missing HF_API_KEY environment variable")
        self.api_key = api_key

    async def search(self, query: str) -> ProviderResult:
        start = time.time()
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "messages": [
                {"role": "user", "content": query}
            ],
            "model": self.MODEL,
            "stream": False,
        }

        async with httpx.AsyncClient(timeout=15) as client:
            try:
                response = await client.post(self.BASE_URL, json=payload, headers=headers)
                response.raise_for_status()
                data = response.json()
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"HuggingFace error: {str(e)}")

        try:
            choice = data["choices"][0]
            message = choice["message"]
            answer = message["content"]
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Unexpected HuggingFace response format: {str(e)}"
            )

        latency = int((time.time() - start) * 1000)

        return {
            "provider_name": self.name,
            "answer": answer,
            "latency_ms": latency,
        }
