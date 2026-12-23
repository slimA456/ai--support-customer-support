from sqlalchemy import text

from database import Base, engine

import models
import ownership_models
import conversation_models
import idempotency_models


with engine.begin() as connection:

    database_name = connection.execute(
        text("SELECT current_database()")
    ).scalar()

    if database_name != "customer_support_v2":

        raise RuntimeError(
            "Incorrect database selected"
        )

    Base.metadata.create_all(
        bind=connection
    )


print("Database tables created successfully")
