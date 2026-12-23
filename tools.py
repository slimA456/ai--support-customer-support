from sqlalchemy.orm import Session

from authorization import get_owned_order

from business_rules import can_cancel_order

from workflows import prepare_support_ticket


def get_order_status(
    db: Session,
    order_id: int,
    customer_id: int
):

    order = get_owned_order(
        db,
        order_id,
        customer_id
    )

    return {
        "order_id": order.id,
        "product_name": order.product_name,
        "status": order.status
    }


def get_product_info(
    db: Session,
    order_id: int,
    customer_id: int
):

    order = get_owned_order(
        db,
        order_id,
        customer_id
    )

    return {
        "order_id": order.id,
        "product_name": order.product_name
    }


def check_cancellation_eligibility(
    db: Session,
    order_id: int,
    customer_id: int
):

    order = get_owned_order(
        db,
        order_id,
        customer_id
    )

    return {
        "order_id": order.id,
        "status": order.status,
        "eligible_for_cancellation":
            can_cancel_order(order.status),
        "cancellation_performed": False
    }


def define_tool(
    name: str,
    description: str,
    include_complaint: bool = False
):

    properties = {
        "order_id": {
            "type": "integer",
            "description": "Customer order ID"
        }
    }

    required = ["order_id"]

    if include_complaint:

        properties["complaint"] = {
            "type": "string",
            "description": "Customer complaint"
        }

        required.append("complaint")

    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
                "additionalProperties": False
            }
        }
    }


TOOLS = [

    define_tool(
        "get_order_status",
        "Retrieve the current order status."
    ),

    define_tool(
        "get_product_info",
        "Retrieve the purchased product."
    ),

    define_tool(
        "check_cancellation_eligibility",
        "Check cancellation eligibility "
        "without cancelling the order."
    ),

    define_tool(
        "prepare_support_ticket",
        "Prepare a support ticket when "
        "the customer explicitly requests "
        "complaint registration. "
        "Requires human confirmation.",
        include_complaint=True
    )
]


TOOL_REGISTRY = {

    "get_order_status":
        get_order_status,

    "get_product_info":
        get_product_info,

    "check_cancellation_eligibility":
        check_cancellation_eligibility,

    "prepare_support_ticket":
        prepare_support_ticket
}