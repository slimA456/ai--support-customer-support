# SupportAI Frontend

The customer-facing interface for the SupportAI customer support automation platform.

## Features

- Customer registration and authentication.
- Customer profile onboarding.
- AI assistant with persistent conversations.
- Human-in-the-loop support ticket approval.
- Demo order creation.
- Searchable order and support ticket history.
- Responsive interface and error handling.

## Technology Stack

React, TypeScript, Vite, Tailwind CSS, TanStack Query, Zod, Vitest and MSW.

## Local Development

Ensure the FastAPI backend is running on port 8002.

```bash
npm ci
npm run dev
```

The frontend runs at http://127.0.0.1:5175.

API requests are proxied to the FastAPI backend through Vite during local development.

## Testing

```bash
npx vitest run --maxWorkers 1 --testTimeout 15000
```

Latest recorded result: 58 tests passed.

## Build and Lint

```bash
npm run build
npm run lint
```

## Deployment

The frontend is containerized using Docker and Nginx and deployed on Render.

[Live demonstration](https://supportai-frontend-qqu6.onrender.com)

For system architecture, backend installation, security design and project limitations, see the [main project README](../README.md).

## Status

V1 released and feature-frozen.