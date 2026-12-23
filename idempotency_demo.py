from uuid import uuid4


processed_requests = {}

tickets = []


def create_ticket(
    idempotency_key: str,
    complaint: str
) -> dict:

    if idempotency_key in processed_requests:

        previous_request = processed_requests[
            idempotency_key
        ]

        if previous_request["complaint"] != complaint:

            raise ValueError(
                "Idempotency key reused with different input"
            )

        print("Duplicate request detected")

        return previous_request["result"].copy()

    ticket = {
        "ticket_id": len(tickets) + 1,
        "complaint": complaint,
        "status": "open"
    }

    tickets.append(ticket)

    processed_requests[idempotency_key] = {
        "complaint": complaint,
        "result": ticket.copy()
    }

    print("New ticket created")

    return ticket.copy()


def main():

    request_key = str(uuid4())

    for attempt in range(1, 4):

        print(f"\nRequest {attempt}")

        result = create_ticket(
            idempotency_key=request_key,
            complaint="Laptop screen damaged"
        )

        print(result)

    print(f"\nTotal tickets created: {len(tickets)}")

    print("\nTesting conflicting request")

    try:

        create_ticket(
            idempotency_key=request_key,
            complaint="Battery damaged"
        )

    except ValueError as error:

        print(f"Request blocked: {error}")

    print(f"Final ticket count: {len(tickets)}")


if __name__ == "__main__":

    main()
