### Database setup

Create a dedicated PostgreSQL database named `customer_support_v2` and configure the application database credentials in `.env`.

The configured database role must have the necessary permissions to initialize the schema.

Initialize the required tables:

powershell
python create_tables.py

The initialization script explicitly verifies that the connected database is named `customer_support_v2` before creating tables.

Use a separate disposable database and dedicated test credentials for automated testing. Never run integration tests against a production database.



Email delivery and scheduled automation are configurable features. Both are disabled by default in the environment template:

EMAIL_ENABLED=false
SCHEDULER_ENABLED=false


Enable these features only after configuring the required services and verifying the deployment environment.