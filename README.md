# SupportAI — AI-Powered Customer Support Automation

![Python](https://img.shields.io/badge/Python-Backend-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-REST_API-009688)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-336791)
![React](https://img.shields.io/badge/React-Frontend-61DAFB)
![Docker](https://img.shields.io/badge/Docker-Deployment-2496ED)
![Status](https://img.shields.io/badge/Status-V1_Released-success)

## Overview

SupportAI is a full-stack AI-powered customer support automation platform demonstrating secure backend engineering, controlled AI tool execution, persistent conversations, and human-in-the-loop business workflows.

Unlike a standalone chatbot, SupportAI connects an AI assistant to authenticated business services, a relational database, and controlled automation workflows.

## Live Demonstration

- [Live Application](https://supportai-frontend-qqu6.onrender.com)
- [Backend API](https://ai-support-customer-support.onrender.com)
- [Interactive API Documentation](https://ai-support-customer-support.onrender.com/docs)

SupportAI is a portfolio demonstration. Orders are simulated and do not involve payments or physical deliveries.

## Application Screenshots

### Customer Dashboard

![Customer Dashboard](docs/screenshots/02-dashboard.png)

### AI Customer Support Assistant

![AI Assistant](docs/screenshots/03-ai-assistant.png)

### Human-in-the-Loop Approval

![Human Approval](docs/screenshots/04-human-approval.png)

### Order Management

![Order Management](docs/screenshots/06-order-management.png)

### Interactive API Documentation

![Swagger API Documentation](docs/screenshots/07-api-documentation.png)

Additional screenshots, including mobile responsiveness, authentication and support ticket history, are available in the [screenshots directory](docs/screenshots/).


## Business Problem

Customer support teams spend significant time answering repetitive questions, checking order statuses, recording complaints, and creating support tickets.

SupportAI demonstrates how these activities can be automated while maintaining authentication, authorization, data integrity, and human approval.

## Core Features

### AI Customer Support

- Groq-powered AI assistant.
- Controlled tool calling.
- Persistent conversation history.
- Context-aware customer interactions.
- Authenticated order status retrieval.
- Product information retrieval.
- Cancellation eligibility checks.

### Authentication and Customer Management

- Customer registration and login.
- JWT-based authentication.
- Argon2 password hashing.
- Customer profile onboarding.
- Role-based authorization.
- Customer resource ownership checks.

### Order Management

- Authenticated demo order creation.
- Order status retrieval.
- Searchable order history.
- Status filtering and pagination.
- Frontend duplicate-submission protection.

### Human-in-the-Loop Automation

- Customer complaint validation.
- Pending support ticket preparation.
- Explicit approval or rejection.
- Idempotent ticket confirmation.
- Transactional ticket creation.
- Background notification handling.

### Operational Automation

- Scheduled support reports.
- Retry mechanisms for transient failures.
- Email service integration.
- Background task execution.
- Structured logging and request tracking.
- Rate limiting and security headers.

Email delivery and scheduled automation are configurable features. Both are disabled by default in the environment template:

```env
EMAIL_ENABLED=false
SCHEDULER_ENABLED=false
```

Enable these features only after configuring the required services and verifying the deployment environment.

## Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI |
| Database | PostgreSQL, Neon |
| ORM | SQLAlchemy |
| Validation | Pydantic, Zod |
| AI Integration | Groq API |
| Authentication | JWT, Argon2 |
| Scheduling | APScheduler |
| Frontend | React, TypeScript |
| Styling | Tailwind CSS |
| Server State | TanStack Query |
| Backend Testing | pytest |
| Frontend Testing | Vitest, Testing Library, MSW |
| Browser Testing | Playwright |
| Containerization | Docker |
| Reverse Proxy | Nginx |
| Cloud Hosting | Render |
| Version Control | Git, GitHub |

## System Architecture

```mermaid
flowchart TD
    A[Customer Browser] --> B[React and TypeScript Frontend]
    B --> C[Nginx Reverse Proxy]
    C --> D[FastAPI Backend]

    D --> E[Authentication and Authorization]
    D --> F[AI Agent]
    D --> G[Business Services]
    D --> H[Approval Workflows]
    D --> I[Automation Services]

    F --> J[Groq API]
    F --> K[Controlled Tools]
    K --> G

    E --> L[SQLAlchemy]
    G --> L
    H --> L
    I --> L

    L --> M[(PostgreSQL - Neon)]
    I --> N[Reporting and Notifications]
```

## Human-in-the-Loop Workflow

```mermaid
flowchart TD
    A[Customer submits complaint] --> B[Authenticate customer]
    B --> C[Validate complaint and ownership]
    C --> D[Prepare pending support ticket]
    D --> E[Request human approval]
    E --> F{Customer approves?}
    F -->|Yes| G[Confirm pending ticket]
    F -->|No| H[Reject request]
    G --> I[Create ticket transactionally]
    I --> J[Return confirmed ticket ID]
    I --> K[Background notification]
```

The AI assistant does not receive unrestricted database access. Business operations are exposed through controlled tools and validated backend services.

## Repository Structure

```text
customer-support-v2/
├── main.py
├── agent.py
├── database.py
├── models.py
├── schemas.py
├── crud.py
├── tools.py
├── workflows.py
├── business_rules.py
├── auth_routes.py
├── authorization.py
├── security.py
├── approval_routes.py
├── profile_routes.py
├── customer_history_routes.py
├── conversation_routes.py
├── conversation_service.py
├── idempotency_service.py
├── retry_service.py
├── database_retry.py
├── scheduler.py
├── scheduled_jobs.py
├── reporting_service.py
├── email_service.py
├── notifications.py
├── logging_config.py
├── middleware.py
├── rate_limit.py
├── tests/
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── features/
│   │   ├── hooks/
│   │   ├── layouts/
│   │   ├── pages/
│   │   ├── routes/
│   │   ├── test/
│   │   └── types/
│   ├── e2e/
│   ├── Dockerfile.render
│   └── nginx.render.conf
├── docker/
├── Dockerfile
├── compose.yaml
├── requirements.txt
├── requirements-dev.txt
├── constraints.txt
├── .env.example
└── README.md
```

## Local Installation

### Prerequisites

- Python
- Node.js and npm
- PostgreSQL
- Git
- Groq API key

### Clone the repository

```bash
git clone https://github.com/slimA456/ai--support-customer-support.git
cd ai--support-customer-support
```

### Configure the backend

Create and activate a virtual environment on Windows:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Create a local environment configuration:

```powershell
Copy-Item .env.example .env
```

Configure the required environment variables.

| Variable | Purpose |
|---|---|
| GROQ_API_KEY | AI provider credential |
| GROQ_MODEL | AI model configuration |
| DB_HOST | PostgreSQL hostname |
| DB_PORT | PostgreSQL port |
| DB_NAME | Application database name |
| DB_USER | Application database role |
| DB_PASSWORD | Application database password |
| JWT_SECRET_KEY | JWT signing secret |
| TEST_DB_USER | Dedicated test database role |
| TEST_DB_PASSWORD | Test database password |
| EMAIL_ENABLED | Enable email delivery |
| SCHEDULER_ENABLED | Enable scheduled automation |

See `.env.example` for SMTP and optional PostgreSQL TLS settings.

Never commit actual credentials or the `.env` file.

### Database setup

Create a dedicated PostgreSQL database named `customer_support_v2`.

Configure the database credentials in `.env`. The configured database role must have the necessary permissions to initialize the schema.

Initialize the required tables:

```powershell
python create_tables.py
```

The initialization script verifies that the connected database is named `customer_support_v2` before creating tables.

Use a separate disposable database and dedicated test credentials for automated testing. Never run integration tests against a production database.

### Start the backend

```powershell
python -m uvicorn main:app --host 127.0.0.1 --port 8002
```

- Backend: http://127.0.0.1:8002
- Swagger documentation: http://127.0.0.1:8002/docs

### Start the frontend

Open a separate terminal from the repository root:

```powershell
cd frontend
npm ci
npm run dev
```

Frontend: http://127.0.0.1:5175

Vite proxies local API requests to the FastAPI backend.

## Selected API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Application health response |
| POST | `/auth/register` | Register a customer |
| POST | `/auth/login` | Authenticate a user |
| GET | `/auth/me` | Retrieve authenticated user |
| POST | `/profile/create` | Create customer profile |
| GET | `/profile/me` | Retrieve customer profile |
| POST | `/orders` | Create a demo order |
| GET | `/orders/{order_id}` | Retrieve order information |
| GET | `/profile/orders` | Retrieve order history |
| GET | `/profile/tickets` | Retrieve ticket history |
| POST | `/chat` | Interact with the AI assistant |
| POST | `/approvals/confirm` | Confirm or reject approval |

Protected endpoints require appropriate authentication and authorization.

## Security Design

- Argon2 password hashing.
- Expiring JWT access tokens.
- Role-based access control.
- Customer resource ownership checks.
- Request and response validation.
- Restricted AI tool execution.
- Explicit approval for ticket creation.
- Rate limiting.
- HTTP security headers.
- Environment-based secret management.
- TLS-enabled cloud database connections.

These controls demonstrate security-conscious engineering but do not constitute independent security certification.

## Reliability and Error Handling

- Transaction rollback on database failures.
- Idempotent support ticket confirmation.
- Retries for selected transient failures.
- Background notification execution.
- Structured logging and request identifiers.
- Frontend loading and error states.
- React error boundaries.
- Runtime response validation.
- Protection against repeated frontend submissions.

## Testing

### Recorded Verification Results

| Verification | Result |
|---|---|
| Backend automated tests | 181 passed |
| Frontend automated tests | 58 passed |
| Frontend production build | Passed |
| Frontend lint verification | Passed |
| Local browser acceptance | 10/10 reported passed |
| Public browser acceptance | 10/10 reported passed |

These are recorded development results, not continuous guarantees of system health.

### Run Backend Tests

```powershell
python -m pip install -r requirements-dev.txt
```

Configure the dedicated test database and test credentials before running:

```powershell
python -m pytest -q
```

### Run Frontend Tests

```powershell
cd frontend
npx vitest run --maxWorkers 1 --testTimeout 15000
```

### Production Build and Lint

```powershell
npm run build
npm run lint
```

## Deployment

SupportAI uses a containerized cloud deployment architecture.

- FastAPI backend hosted on Render.
- React frontend hosted on Render using Nginx.
- Nginx proxies frontend API requests to the backend.
- PostgreSQL hosted on Neon.
- Credentials managed through environment variables.
- GitHub provides source control and deployment integration.

## Engineering Decisions

| Decision | Reason |
|---|---|
| FastAPI | Typed and validated REST APIs |
| PostgreSQL | Relational integrity and transactions |
| Controlled AI tools | Restrict AI access to approved operations |
| Human approval | Prevent unapproved ticket creation |
| Idempotent confirmation | Reduce duplicate support tickets |
| Separate test database | Protect application data |
| Retry mechanisms | Handle selected temporary failures |
| Docker | Reproducible deployment environments |
| Runtime validation | Detect malformed API responses |
| Feature freeze | Prioritize stability and maintainability |

## Known Limitations

- SupportAI is a portfolio demonstration, not a commercial customer support service.
- Demo orders do not involve real payments, inventory, or fulfillment.
- AI responses depend on external provider availability and may contain inaccuracies.
- Frontend duplicate-submission protection does not guarantee backend order-creation idempotency.
- In-process background tasks do not provide the durability of a persistent job queue.
- Free-tier cloud hosting may introduce cold-start delays.
- Comprehensive load testing and independent security auditing have not been established.
- Fresh installation on an independent machine has not been verified.

## Project Status

**Version 1 — Released and feature-frozen.**

Maintenance priorities:

- Essential bug fixes.
- Security updates.
- Documentation improvements.
- Deployment stability.

Major feature expansion is deferred.

## Author

**Abu Bakarr**

Python Backend Development | AI Automation | API Integration

This project demonstrates practical experience with backend development, relational databases, secure API design, AI-assisted business workflows, automated testing, and cloud deployment.

[GitHub Profile](https://github.com/slimA456)

