import os

from apscheduler.schedulers.blocking import BlockingScheduler

from scheduled_jobs import run_support_report
from logging_config import logger


def create_scheduler() -> BlockingScheduler:

    scheduler = BlockingScheduler(
        timezone="Africa/Kampala"
    )

    scheduler.add_job(
        run_support_report,
        trigger="cron",
        hour=8,
        minute=0,
        id="daily_support_report",
        name="Daily Support Ticket Report",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        misfire_grace_time=300
    )

    return scheduler


def main() -> None:

    scheduler_enabled = (
        os.getenv("SCHEDULER_ENABLED", "false")
        .strip()
        .lower() == "true"
    )

    if not scheduler_enabled:

        logger.info("Scheduler disabled")

        return

    scheduler = create_scheduler()

    logger.info(
        "Support scheduler started | timezone=Africa/Kampala"
    )

    try:

        scheduler.start()

    except (KeyboardInterrupt, SystemExit):

        logger.info("Support scheduler stopping")

    finally:

        if scheduler.running:

            scheduler.shutdown(wait=True)


if __name__ == "__main__":

    main()
