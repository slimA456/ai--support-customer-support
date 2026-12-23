
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    BackgroundTasks
)

from pydantic import BaseModel, StrictBool

from sqlalchemy.orm import Session

from database import get_db

from authorization import (
    get_current_customer_id
)

from workflows import confirm_support_ticket

from notifications import notify_ticket_created


router = APIRouter(
    prefix="/approvals",
    tags=["Approvals"]
)


class ApprovalRequest(BaseModel):

    conversation_id: UUID

    approval_id: UUID

    approved: StrictBool


@router.post("/confirm")
def confirm_approval(
    request: ApprovalRequest,

    background_tasks: BackgroundTasks,

    customer_id: int = Depends(
        get_current_customer_id
    ),

    db: Session = Depends(get_db)
):

    result = confirm_support_ticket(
        db=db,
        conversation_id=str(
            request.conversation_id
        ),
        customer_id=customer_id,
        approval_id=str(
            request.approval_id
        ),
        approved=request.approved
    )

    if result.get("status") == "expired":

        raise HTTPException(
            status_code=410,
            detail=(
                "This approval has expired. "
                "Please create a new support request."
            )
        )

    if "error" in result:

        raise HTTPException(
            status_code=404,
            detail=result["error"]
        )

    # Register notification only when
    # a new support ticket is created.

    if result.get("ticket_created") is True:

        background_tasks.add_task(
            notify_ticket_created,
            result["ticket_id"]
        )

    return result
