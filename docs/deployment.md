# Deployment Guide

## Recommended Free-Tier-Friendly Setup

- Backend: Render or Railway
- Database: Neon or Render Postgres
- Redis: Upstash or Railway Redis
- Frontend: Vercel or Netlify

## Backend

1. Build from [backend/Dockerfile](../backend/Dockerfile).
2. Set environment variables from `.env.example`.
3. Run Alembic migrations before serving traffic.
4. Expose port `8000`.

## Frontend

1. Build from [frontend/Dockerfile](../frontend/Dockerfile) or static host build command.
2. Set `VITE_API_BASE_URL` to the deployed backend `/api/v1` URL.

## Production Checklist

- Replace `JWT_SECRET_KEY`
- Enable managed Postgres backups
- Restrict CORS to the frontend domain
- Rotate demo accounts and seeded data
- Monitor `/metrics` and application logs
