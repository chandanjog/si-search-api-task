from fastapi import APIRouter, HTTPException, Query, Depends
from app.services.providers.search_service import SearchService
from app.services.providers.open_router_agent import OpenRouterAgent
from app.services.providers.hugging_face_agent import HuggingFaceAgent
from typing import List, Optional
from pydantic import BaseModel, Field
from app.api.deps import (
    CurrentUser,
    SessionDep,
    get_current_active_superuser,
)
import logging
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/search", tags=["search"])

def get_providers():
    providers = []
    try:
        providers.append(OpenRouterAgent())
    except RuntimeError as e:
        logger.warning("OpenRouterAgent not configured: %s", e)

    try:
        providers.append(HuggingFaceAgent())
    except RuntimeError as e:
        logger.warning("HuggingFaceAgent not configured: %s", e)

    return providers

service = SearchService(get_providers())

class SearchMeta(BaseModel):
    agentsUsed: List[str] = Field(default_factory=list)
    agentsFailed: List[str] = Field(default_factory=list)
    degraded: bool = False
    latencyMs: int = 0


class SearchResponse(BaseModel):
    query: str
    result: Optional[str] = None
    meta: SearchMeta


@router.get(
    "/",
    dependencies=[Depends(get_current_active_superuser)],
    response_model=SearchResponse,
)
async def search(query: str = Query(..., description="Search query")):
    if not query.strip():
        raise HTTPException(status_code=400, detail="query is required")

    return await service.search(query)
