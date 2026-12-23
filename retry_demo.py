from retry_service import retry_operation


attempts = 0


def unreliable_operation():

    global attempts

    attempts += 1

    print(f"Executing attempt {attempts}")

    if attempts < 3:

        raise ConnectionError(
            "Temporary connection failure"
        )

    return "Operation successful"


def main():

    result = retry_operation(
        operation=unreliable_operation,
        retryable_exceptions=(ConnectionError,),
        max_attempts=4,
        initial_delay=1,
        max_delay=10,
        jitter=False
    )

    print(result)


if __name__ == "__main__":

    main()
