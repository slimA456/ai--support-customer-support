from datetime import datetime, timedelta
from unittest.mock import patch

from apscheduler.triggers.cron import CronTrigger

from scheduler import create_scheduler, main
from scheduled_jobs import run_support_report


def test_scheduler_registers_daily_job():

    scheduler = create_scheduler()

    job = scheduler.get_job(
        "daily_support_report"
    )

    assert job is not None
    assert job.func is run_support_report


def test_scheduler_uses_cron_trigger():

    scheduler = create_scheduler()

    job = scheduler.get_job(
        "daily_support_report"
    )

    assert isinstance(job.trigger, CronTrigger)


def test_scheduler_uses_correct_timezone():

    scheduler = create_scheduler()

    assert str(scheduler.timezone) == "Africa/Kampala"


def test_scheduler_runs_at_eight_am():

    scheduler = create_scheduler()

    job = scheduler.get_job(
        "daily_support_report"
    )

    now = datetime(
        2026, 12, 22, 9, 0,
        tzinfo=scheduler.timezone
    )

    next_run = job.trigger.get_next_fire_time(
        None,
        now
    )

    assert next_run.day == 23
    assert next_run.hour == 8
    assert next_run.minute == 0
    assert next_run.utcoffset() == timedelta(hours=3)


def test_scheduler_prevents_overlapping_jobs():

    scheduler = create_scheduler()

    job = scheduler.get_job(
        "daily_support_report"
    )

    assert job.max_instances == 1


def test_scheduler_misfire_configuration():

    scheduler = create_scheduler()

    job = scheduler.get_job(
        "daily_support_report"
    )

    assert job.coalesce is True
    assert job.misfire_grace_time == 300


def test_disabled_scheduler_does_not_start(monkeypatch):

    monkeypatch.setenv(
        "SCHEDULER_ENABLED",
        "false"
    )

    with patch(
        "scheduler.create_scheduler"
    ) as create:

        main()

        create.assert_not_called()


def test_enabled_scheduler_starts(monkeypatch):

    monkeypatch.setenv(
        "SCHEDULER_ENABLED",
        "true"
    )

    with patch(
        "scheduler.create_scheduler"
    ) as create:

        instance = create.return_value
        instance.running = False

        main()

        instance.start.assert_called_once()


def test_scheduler_handles_keyboard_interrupt(monkeypatch):

    monkeypatch.setenv(
        "SCHEDULER_ENABLED",
        "true"
    )

    with patch(
        "scheduler.create_scheduler"
    ) as create:

        instance = create.return_value
        instance.running = True

        instance.start.side_effect = KeyboardInterrupt

        main()

        instance.shutdown.assert_called_once_with(
            wait=True
        )
