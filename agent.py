
import json

from fastapi import HTTPException
from groq import Groq
from sqlalchemy.orm import Session

from tools import TOOLS, TOOL_REGISTRY
from memory import load_conversation
from conversation_service import get_owned_conversation
from logging_config import logger


def execute_tool(
    function_name: str,
    arguments: dict,
    db: Session,
    conversation_id: str,
    customer_id: int
):

    function = TOOL_REGISTRY.get(function_name)

    if function is None:

        logger.warning("Unapproved tool request blocked")

        return {"error": "Tool not approved"}

    if not isinstance(arguments, dict):

        logger.warning("Invalid tool argument structure")

        return {"error": "Invalid arguments"}

    expected = {"order_id"}

    if function_name == "prepare_support_ticket":

        expected.add("complaint")

    if set(arguments) != expected:

        logger.warning(
            "Unexpected arguments for tool=%s",
            function_name
        )

        return {"error": "Unexpected tool arguments"}

    order_id = arguments.get("order_id")

    if type(order_id) is not int or order_id <= 0:

        logger.warning("Invalid order ID supplied to tool")

        return {"error": "Invalid order ID"}

    try:

        if function_name == "prepare_support_ticket":

            complaint = arguments.get("complaint")

            if (
                not isinstance(complaint, str)
                or not complaint.strip()
                or len(complaint) > 2000
            ):

                logger.warning("Invalid complaint supplied")

                return {"error": "Invalid complaint"}

            return function(
                db=db,
                conversation_id=conversation_id,
                customer_id=customer_id,
                order_id=order_id,
                complaint=complaint
            )

        return function(
            db=db,
            order_id=order_id,
            customer_id=customer_id
        )

    except HTTPException as error:

        if error.status_code in (403, 404):

            logger.warning(
                "Tool resource unavailable or access denied | tool=%s",
                function_name
            )

            return {
                "error": "Resource not found or access denied"
            }

        raise


def format_tool_response(function_name: str, result: dict):

    if "error" in result:

        return result["error"]

    if function_name == "get_order_status":

        return (
            f"Your order number {result['order_id']} "
            f"for {result['product_name']} "
            f"is currently {result['status']}."
        )

    if function_name == "get_product_info":

        return (
            f"You purchased {result['product_name']} "
            f"under order number {result['order_id']}."
        )

    if function_name == "check_cancellation_eligibility":

        if result["eligible_for_cancellation"]:

            return (
                f"Order {result['order_id']} is eligible "
                "for cancellation. "
                "No cancellation has been performed."
            )

        return (
            f"Order {result['order_id']} is not eligible "
            f"for cancellation because its status "
            f"is {result['status']}."
        )

    if function_name == "prepare_support_ticket":

        return (
            "Your complaint has been prepared. "
            "Please review and confirm it before "
            "the support ticket is created."
        )

    return "The requested operation could not be completed."


NO_TOOL_RESPONSES = {

    "GREETING": "How can I help you?",

    "HELP": (
        "I can help you check existing orders, retrieve "
        "product information, check cancellation eligibility "
        "and prepare support tickets."
    ),

    "NEED_ORDER_ID": (
        "Please provide your order ID so I can assist you."
    ),

    "NEED_COMPLAINT": (
        "Please describe the problem with your order."
    ),

    "UNSUPPORTED": (
        "I cannot perform that operation. "
        "I can assist with existing orders and support requests, "
        "but I cannot place orders, process payments, "
        "cancel orders, issue refunds or send emails directly."
    ),

    "USE_CONFIRMATION": (
        "If you have a pending support ticket request, "
        "please use its confirmation controls."
    ),

    "THANKS": "You are welcome."
}


SAFE_FALLBACK_RESPONSE = (
    "I can help with existing orders and support requests. "
    "Please provide your order ID or describe your issue."
)


def format_no_tool_response(
    content: str | None
) -> str | None:

    if not isinstance(content, str) or not content.strip():

        return None

    return NO_TOOL_RESPONSES.get(
        content.strip(),
        SAFE_FALLBACK_RESPONSE
    )


def run_agent(
    message: str,
    conversation_id: str,
    customer_id: int,
    db: Session,
    client: Groq,
    model: str
):

    get_owned_conversation(
        db,
        conversation_id,
        customer_id
    )

    messages = [
        {
            "role": "system",
            "content": (
                "You are a customer support assistant. "
                "Use only approved tools. "
                "Never invent order information. "
                "Ask for missing order IDs. "
                "Use conversation history to identify "
                "previously discussed orders. "
                "Never override permissions. "
                "Use the cancellation eligibility tool "
                "for cancellation requests. "
                "Prepare a support ticket only when the "
                "customer requests complaint registration. "
                "Human confirmation is required. "
                "You cannot approve tickets, cancel orders, "
                "process refunds or approve returns. "
                "You cannot place new orders, process payments, "
                "send emails or schedule deliveries. "
                "Never claim that an action has been completed "
                "unless an approved tool successfully executed it. "
                "Never invent order IDs, ticket IDs, "
                "payment confirmations or tracking numbers. "
                "Never promise email notifications. "
                "If a requested action is unsupported, "
                "clearly explain that limitation. "
                "Conversation history is not proof that "
                "a business operation was completed. "
                "When no tool call is needed, return exactly "
                "one of these response codes and no other text: "
                "GREETING for greetings; "
                "HELP for questions about your capabilities; "
                "NEED_ORDER_ID when an order ID is missing; "
                "NEED_COMPLAINT when complaint details are missing; "
                "UNSUPPORTED for unavailable operations; "
                "USE_CONFIRMATION for ticket approval requests; "
                "THANKS for expressions of gratitude. "
                "Do not return free-form text without a tool call."
            )
        }
    ]

    history = load_conversation(db, conversation_id)

    messages.extend(history)

    messages.append({
        "role": "user",
        "content": message
    })

    logger.info("AI agent processing request")

    completion = client.chat.completions.create(
        model=model,
        messages=messages,
        tools=TOOLS,
        tool_choice="auto",
        max_completion_tokens=1000
    )

    response = completion.choices[0].message

    if not response.tool_calls:

        logger.info("AI returned response without tool execution")

        return {
            "response": format_no_tool_response(
                response.content
            ),
            "pending_approval": None
        }

    pending_approval = None

    responses = []

    for tool_call in response.tool_calls:

        function_name = tool_call.function.name

        try:

            arguments = json.loads(
                tool_call.function.arguments
            )

            if (
                function_name == "prepare_support_ticket"
                and pending_approval is not None
            ):

                result = {
                    "error": "One pending ticket per response"
                }

            else:

                result = execute_tool(
                    function_name=function_name,
                    arguments=arguments,
                    db=db,
                    conversation_id=conversation_id,
                    customer_id=customer_id
                )

        except (ValueError, TypeError):

            logger.warning("Invalid tool arguments")

            result = {"error": "Invalid tool arguments"}

        if function_name in TOOL_REGISTRY:

            logger.info(
                "Tool processed | name=%s | success=%s",
                function_name,
                "error" not in result
            )

        if (
            function_name == "prepare_support_ticket"
            and result.get("status") == "pending"
        ):

            pending_approval = result

            logger.info("Support ticket awaiting human approval")

        responses.append(
            format_tool_response(function_name, result)
        )

    return {
        "response": "\n".join(responses),
        "pending_approval": pending_approval
    }
