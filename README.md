# Digital Banking Management System

A beginner-friendly FastAPI backend for managing FinBank users, manager assignments, bank accounts, transactions, and audit history. The API uses PostgreSQL, SQLAlchemy, Pydantic, and Alembic.

## Setup

Requirements: Python 3.13+ and PostgreSQL.

1. Install [uv](https://docs.astral.sh/uv/) if it is not already installed.
2. Create a PostgreSQL database named `dbms`.
3. Copy `.env.example` to `.env`, set `DATABASE_URL`, and replace `SECRET_KEY` with a unique value (for example, generate one with `openssl rand -hex 32`).
4. Install project dependencies and apply the database migration:

   ```bash
   uv sync
   uv run alembic upgrade head
   uv run python scripts/seed.py
   ```

5. Start the API:

   ```bash
   uv run uvicorn app.main:app --reload
   ```

Open `http://127.0.0.1:8000/docs` to explore and call the endpoints. `POST /auth/login` verifies a user's email and password and returns access and refresh tokens. The other endpoints do not currently enforce those tokens, so this API does not yet provide authorization.

## Main endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `POST` | `/auth/login` | Authenticate a user and issue JWTs |
| `POST` | `/users` | Create a client or manager |
| `GET` | `/users` | Search and page through users |
| `GET` / `PATCH` | `/users/{user_id}` | View or update a user profile |
| `PATCH` | `/users/{user_id}/status` | Block or unblock a user |
| `POST` / `PUT` | `/assignments` / `/assignments/{client_id}` | Assign or reassign a client |
| `GET` | `/assignments` | View assignments |
| `POST` / `GET` | `/accounts` | Open accounts or list accounts |
| `GET` | `/accounts/{account_id}` | View one account |
| `PATCH` | `/accounts/{account_id}/status` | Block or unblock an account |
| `POST` | `/transactions/deposits` | Deposit to a client's account |
| `POST` | `/transactions/withdrawals` | Withdraw subject to account rules |
| `POST` | `/transactions/transfers` | Transfer between the client's own accounts |
| `GET` | `/transactions` | Filter and page through transaction history |
| `GET` | `/audit-logs` | View the audit trail |

List endpoints share `page`, `size`, `sort`, and `order` query parameters. Financial amounts are decimal values with two decimal places. A client can have one current account and one savings account. Current-account withdrawals are capped at 2,000 MAD per operation and 5,000 MAD per day; savings withdrawals are capped at 500 MAD per operation and 1,000 MAD per day.

## Project layout

- `app/core/`: configuration, database session, pagination, and exception handling.
- `app/modules/`: feature modules with routers, service contracts, repositories, schemas, and mappers.
- `alembic/`: versioned database migrations.
- `docs/class-diagram.puml`: PlantUML class diagram.
- `scripts/seed.py`: creates the three role records and the initial administrator.

The application does not create tables at startup. Apply Alembic migrations before launching it.