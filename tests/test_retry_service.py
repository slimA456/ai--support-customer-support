from unittest.mock import Mock, patch

import pytest

from retry_service import retry_operation


def test_success_without_retry():

    operation = Mock(return_value="success")

    with patch("retry_service.time.sleep") as sleep:

        result = retry_operation(
            operation,
            (ConnectionError,)
        )

        assert result == "success"
        operation.assert_called_once()
        sleep.assert_not_called()


def test_temporary_failure_recovers():

    operation = Mock(
        side_effect=[
            ConnectionError("Temporary failure"),
            "success"
        ]
    )

    with patch("retry_service.time.sleep") as sleep:

        result = retry_operation(
            operation,
            (ConnectionError,),
            jitter=False
        )

        assert result == "success"
        assert operation.call_count == 2

        sleep.assert_called_once_with(1.0)


def test_maximum_attempts_are_enforced():

    operation = Mock(
        side_effect=ConnectionError("Unavailable")
    )

    with patch("retry_service.time.sleep") as sleep:

        with pytest.raises(ConnectionError):

            retry_operation(
                operation,
                (ConnectionError,),
                max_attempts=3,
                jitter=False
            )

        assert operation.call_count == 3
        assert sleep.call_count == 2


def test_permanent_failure_is_not_retried():

    operation = Mock(
        side_effect=ValueError("Invalid input")
    )

    with patch("retry_service.time.sleep") as sleep:

        with pytest.raises(ValueError):

            retry_operation(
                operation,
                (ConnectionError,)
            )

        operation.assert_called_once()
        sleep.assert_not_called()


def test_exponential_backoff():

    operation = Mock(
        side_effect=[
            ConnectionError(),
            ConnectionError(),
            ConnectionError(),
            "success"
        ]
    )

    with patch("retry_service.time.sleep") as sleep:

        result = retry_operation(
            operation,
            (ConnectionError,),
            max_attempts=4,
            initial_delay=1,
            jitter=False
        )

        assert result == "success"

        delays = [
            call.args[0]
            for call in sleep.call_args_list
        ]

        assert delays == [1, 2, 4]


def test_maximum_delay_is_enforced():

    operation = Mock(
        side_effect=ConnectionError()
    )

    with patch("retry_service.time.sleep") as sleep:

        with pytest.raises(ConnectionError):

            retry_operation(
                operation,
                (ConnectionError,),
                max_attempts=6,
                initial_delay=1,
                max_delay=3,
                jitter=False
            )

        delays = [
            call.args[0]
            for call in sleep.call_args_list
        ]

        assert delays == [1, 2, 3, 3, 3]


def test_jitter_is_applied():

    operation = Mock(
        side_effect=[
            ConnectionError(),
            "success"
        ]
    )

    with patch(
        "retry_service.random.uniform",
        return_value=0.75
    ) as random_delay:

        with patch("retry_service.time.sleep") as sleep:

            result = retry_operation(
                operation,
                (ConnectionError,),
                initial_delay=1,
                jitter=True
            )

            assert result == "success"

            random_delay.assert_called_once_with(
                0.5,
                1
            )

            sleep.assert_called_once_with(0.75)


@pytest.mark.parametrize(
    "settings",
    [
        {"max_attempts": 0},
        {"initial_delay": 0},
        {"initial_delay": -1},
        {"initial_delay": 5, "max_delay": 2}
    ]
)
def test_invalid_retry_configuration(settings):

    operation = Mock()

    with pytest.raises(ValueError):

        retry_operation(
            operation,
            (ConnectionError,),
            **settings
        )

    operation.assert_not_called()


def test_single_attempt_does_not_wait():

    operation = Mock(
        side_effect=ConnectionError()
    )

    with patch("retry_service.time.sleep") as sleep:

        with pytest.raises(ConnectionError):

            retry_operation(
                operation,
                (ConnectionError,),
                max_attempts=1
            )

        operation.assert_called_once()
        sleep.assert_not_called()
