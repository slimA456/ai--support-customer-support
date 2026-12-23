from datetime import datetime, timezone

from apscheduler.schedulers.blocking import BlockingScheduler

from logging_config import logger


def scheduled_job() -> None:

    logger.info(
        "Scheduled job executed | time=%s",
        datetime.now(timezone.utc).isoformat()
    )


def main() -> None:

    scheduler = BlockingScheduler(
        timezone="UTC"
    )

    scheduler.add_job(
        scheduled_job,
        trigger="interval",
        seconds=10,
        id="demo_job",
        max_instances=1,
        coalesce=True,
        misfire_grace_time=30
    )

    logger.info("Scheduler started")

    try:

        scheduler.start()

    except (KeyboardInterrupt, SystemExit):

        logger.info("Scheduler stopping")

    finally:

        if scheduler.running:

            scheduler.shutdown(wait=True)


if __name__ == "__main__":

    main()
