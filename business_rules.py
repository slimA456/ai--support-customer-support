def can_cancel_order(status: str) -> bool:

    allowed_statuses = [
        "pending",
        "processing"
    ]

    return status in allowed_statuses