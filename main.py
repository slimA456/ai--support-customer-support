
import os

from uuid import UUID
from pathlib import Path
from dotenv import load_dotenv

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from groq import Groq, APIError
from sqlalchemy.orm import Session

from database import get_db
from rate_limit import enforce_chat_limit
from routes import router
from approval_routes import router as approval_router
from auth_routes import router as auth_router
from profile_routes import router as profile_router
from conversation_routes import router as conversation_router
from customer_history_routes import router as customer_history_router

from authorization import get_current_customer_id
from conversation_service import resolve_conversation
from agent import run_agent
from memory import save_conversation

from logging_config import logger
from exception_handlers import register_exception_handlers
from middleware import request_tracking_middleware


env_path = Path(__file__).resolve().parent / ".env"

load_dotenv(env_path)

api_key = os.getenv("GROQ_API_KEY")

model = "openai/gpt-oss-120b"

if not api_key:

    logger.critical("AI provider configuration missing")

    raise ValueError("GROQ_API_KEY is missing")


app = FastAPI(title="AI Customer Support")

app.middleware("http")(request_tracking_middleware)

register_exception_handlers(app)

app.include_router(router)
app.include_router(approval_router)
app.include_router(auth_router)
app.include_router(profile_router)
app.include_router(conversation_router)
app.include_router(customer_history_router)

client = Groq(api_key=api_key)

logger.info("Customer support application initialized")


class ChatRequest(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=2000
    )

    conversation_id: UUID | None = None


@app.get("/")
def home():

    return {
        "message": "AI Customer Support is running"
    }


@app.post("/chat")
def chat(
    request: ChatRequest,
    customer_id: int = Depends(get_current_customer_id),
    db: Session = Depends(get_db)
):

    enforce_chat_limit(customer_id)

    logger.info("Authenticated chat request received")

    try:

        conversation = resolve_conversation(
            db=db,
            customer_id=customer_id,
            conversation_id=(
                str(request.conversation_id)
                if request.conversation_id
                else None
            )
        )

        conversation_id = conversation.id

        result = run_agent(
            message=request.message,
            conversation_id=conversation_id,
            customer_id=customer_id,
            db=db,
            client=client,
            model=model
        )

        response = result["response"]

        if not response:

            logger.warning("AI returned an empty response")

            raise HTTPException(
                status_code=502,
                detail="AI returned an empty response"
            )

        save_conversation(
            db,
            conversation_id,
            request.message,
            response
        )

        logger.info(
            "Chat request completed | pending_approval=%s",
            result["pending_approval"] is not None
        )

        return {
            "conversation_id": conversation_id,
            "customer_message": request.message,
            "response": response,
            "pending_approval": result["pending_approval"]
        }

    except APIError as error:

        db.rollback()

        logger.error(
            "AI provider request failed | type=%s | status=%s",
            type(error).__name__,
            getattr(error, "status_code", None)
        )

        raise HTTPException(
            status_code=502,
            detail="AI service temporarily unavailable"
        ) from None

    except Exception:

        db.rollback()

        raise
