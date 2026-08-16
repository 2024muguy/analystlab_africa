# Database Migrations

This directory contains database migration scripts for CV Architect Pro.

## For Neon DB (PostgreSQL)

Migrations are managed using Alembic. To create and run migrations:

```bash
# Install Alembic
pip install alembic

# Initialize Alembic
alembic init migrations

# Create a new migration
alembic revision --autogenerate -m "Description of change"

# Run migrations
alembic upgrade head

# Rollback
alembic downgrade -1