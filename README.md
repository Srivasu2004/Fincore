
# FinCore – Digital Wallet & Payment Processing Platform

FinCore is a Python-based simulated digital wallet and payment processing application. It demonstrates how digital wallet systems manage users, wallet balances, beneficiaries, transfers, transaction records, and payment-related operations.

The project is designed as an educational fintech application using FastAPI, Streamlit, SQLAlchemy, and SQLite.

## 1. Project Overview

FinCore provides a simplified environment for understanding digital payment processing and financial transaction management.

### Main Features

- User registration and login
- JWT-based authentication
- Role-based authorization
- Digital wallet creation
- Wallet balance checking
- Wallet top-ups
- Beneficiary management
- Wallet-to-wallet transfers
- Idempotency key support
- Double-entry ledger records
- Transaction statements
- Dispute management
- Audit logging
- Basic operational risk monitoring
- Ledger balance verification
- REST API documentation

## 2. Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| Backend | Python, FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy |
| Authentication | JWT |
| Password Security | Password hashing |
| API Testing | Pytest |
| HTTP Client | Requests |
| Containerization | Docker |
| Container Management | Docker Compose |
| API Documentation | Swagger UI |

## 3. Project Structure

```text
FinCore/
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── auth.py
│   ├── services.py
│   └── requirements.txt
│
├── frontend/
│   └── app.py
│
├── tests/
│   └── test_api.py
│
├── docs/
│   ├── architecture.md
│   └── database-design.md
│
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## 4. Requirements

Install the following before running the project:

- Python 3.10 or later
- pip
- Visual Studio Code (recommended)
- Git (optional)
- Docker Desktop (optional)

## 5. Installation and Setup

### Step 1: Clone the Repository

```bash
git clone <your-github-repository-url>
cd FinCore
```

### Step 2: Create a Virtual Environment

Windows:

```powershell
python -m venv venv
```

Activate the environment:

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, you can use:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
pip install -r backend/requirements.txt
```

### Step 4: Configure Environment Variables

Copy `.env.example` to `.env`.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Update the `.env` file:

```env
APP_NAME=FinCore
APP_ENV=development
DATABASE_URL=sqlite:///./fincore.db
JWT_SECRET=replace_with_a_long_random_secret
ACCESS_TOKEN_EXPIRE_MINUTES=240
```

Use a strong, private JWT secret. Never commit your real `.env` file to GitHub.

## 6. Running the Backend

From the project root directory, run:

```bash
uvicorn backend.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

### API Documentation

Open the following URL in your browser:

```text
http://127.0.0.1:8000/docs
```

The Swagger UI allows you to explore and test the available API endpoints.

## 7. Running the Frontend

Open a second terminal from the project root.

Activate the virtual environment if necessary:

```powershell
.\venv\Scripts\Activate.ps1
```

Run Streamlit:

```bash
streamlit run frontend/app.py
```

Frontend URL:

```text
http://localhost:8501
```

If the frontend asks for the backend URL, enter:

```text
http://127.0.0.1:8000
```

## 8. Available API Endpoints

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a new user |
| POST | `/auth/login` | Authenticate a user |
| GET | `/me` | Get current user information |

### Wallet

| Method | Endpoint | Description |
|---|---|---|
| GET | `/wallet` | Get wallet information and balance |
| POST | `/wallet/topup` | Add simulated funds |

### Beneficiaries

| Method | Endpoint | Description |
|---|---|---|
| POST | `/beneficiaries` | Add a beneficiary |
| GET | `/beneficiaries` | List beneficiaries |

### Transfers

| Method | Endpoint | Description |
|---|---|---|
| POST | `/transfers` | Create a wallet transfer |
| GET | `/transfers` | View transfer history |
| GET | `/statements` | View transaction statements |

### Disputes

| Method | Endpoint | Description |
|---|---|---|
| POST | `/disputes` | Create a transaction dispute |
| GET | `/disputes` | View disputes |

### Operations

| Method | Endpoint | Description |
|---|---|---|
| GET | `/operations/risk` | View basic risk information |
| GET | `/operations/audit` | View audit logs |
| GET | `/operations/payment-events` | View payment events |
| GET | `/operations/ledger-check` | Verify ledger totals |

## 9. Testing

Run the automated tests from the project root:

```bash
pytest -v
```

The test suite includes basic checks for:

- Backend health
- User registration
- Successful login
- Invalid registration
- Invalid login

Additional tests should be added for transfers, insufficient funds, idempotency, authorization, and ledger consistency.

## 10. Running with Docker

Make sure Docker Desktop is installed and running.

Set the JWT secret in your PowerShell terminal:

```powershell
$env:JWT_SECRET="your-long-random-secret"
```

Build and start the containers:

```bash
docker compose up --build
```

Backend:

```text
http://localhost:8000
```

Frontend:

```text
http://localhost:8501
```

Swagger documentation:

```text
http://localhost:8000/docs
```

Stop the containers:

```bash
docker compose down
```

To remove the stored database volume as well:

```bash
docker compose down -v
```

**Note:** Removing the volume deletes the database data stored in it.

## 11. Financial Transaction Workflow

A simplified wallet transfer follows these steps:

1. A customer registers and logs in.
2. The system creates a wallet for the customer.
3. The customer adds simulated funds.
4. The customer adds a beneficiary.
5. The customer initiates a transfer.
6. The backend validates the transfer request.
7. The backend checks the sender's wallet balance.
8. The transfer is recorded.
9. Corresponding debit and credit ledger entries are created.
10. The transaction is committed to the database.

### Example

A customer transfers ₹500 to another customer.

| Account | Debit | Credit |
|---|---:|---:|
| Sender | ₹500 | ₹0 |
| Receiver | ₹0 | ₹500 |
| Total | ₹500 | ₹500 |

This illustrates the double-entry bookkeeping principle.

## 12. Security Features

- Hashed passwords
- JWT authentication
- Role-based access control
- Authenticated API endpoints
- User-specific data access
- Audit logging
- Request validation
- Positive transaction amount validation

## 13. Future Enhancements

The following features can be added to make FinCore more advanced:

- PostgreSQL database integration
- Redis caching
- Alembic database migrations
- Payment gateway integration
- Secure webhook signature verification
- Refund and reversal processing
- Transaction settlement
- Advanced fraud detection
- Multi-factor authentication
- Rate limiting
- Structured application logging
- Monitoring and observability
- CI/CD with GitHub Actions
- Advanced automated testing

## 14. Important Disclaimer

FinCore is an educational payment-processing simulation. Wallet top-ups and transfers do not move real money and are not connected to a real banking network or payment gateway.

The starter implementation is not production-ready. Real financial applications require additional security controls, concurrency-safe transaction processing, regulatory compliance, operational monitoring, and independent security review.

## 15. Author

**Project Name:** FinCore  
**Category:** FinTech / Digital Wallet / Payment Processing  
**Backend:** Python and FastAPI  
**Frontend:** Streamlit  
**Database:** SQLite with SQLAlchemy  

## 16. Conclusion

FinCore demonstrates the fundamental concepts behind digital wallet and payment processing systems. It provides practical experience with REST APIs, authentication, database relationships, financial ledger entries, transaction validation, and automated testing.

The project can be extended into a more advanced fintech application by introducing PostgreSQL, Redis, payment gateway integrations, and production-grade transaction management.
