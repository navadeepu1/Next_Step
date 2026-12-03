from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.schemas.chat import ChatRequest, ChatResponse
from app.schemas.common import error_payload
from app.services.chat import answer_chat
from app.services.opportunities import get_opportunity

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, request: Request) -> ChatResponse | JSONResponse:
    history = [item.model_dump() for item in payload.history]
    opportunity_context = None
    if payload.opportunity_id:
        session = request.app.state.session_factory()
        try:
            opportunity = get_opportunity(session, payload.opportunity_id)
            if opportunity is None or not opportunity.active:
                return JSONResponse(
                    status_code=404,
                    content=error_payload(
                        "not_found",
                        "Opportunity not found.",
                        [{"field": "opportunity_id", "message": "Opportunity not found."}],
                    ),
                )
            opportunity_context = {
                "title": opportunity.title,
                "category": opportunity.category,
                "description": opportunity.description,
                "criteria": opportunity.criteria or {},
                "documents": list(opportunity.documents or []),
                "official_url": opportunity.official_url,
                "source_name": opportunity.source_name,
                "verified": opportunity.verified,
                "last_verified": (
                    opportunity.last_verified.isoformat()
                    if opportunity.last_verified
                    else None
                ),
            }
        finally:
            session.close()
    reply, source = answer_chat(payload.message, history, opportunity_context)
    return ChatResponse(
        reply=reply,
        source=source,
        provider=get_settings().ai_provider if source == "ai" else "template",
    )
