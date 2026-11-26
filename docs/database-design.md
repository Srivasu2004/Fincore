
# FinCore – Database Design

## 1. Overview

FinCore is a simulated digital wallet and payment processing platform. It uses a relational database to store user accounts, wallets, beneficiaries, transfers, ledger entries, disputes, audit logs, and payment events.

The database is designed to support:
- User registration and authentication
- Wallet creation and balance tracking
- Wallet top-ups
- Transfers between users
- Double-entry bookkeeping
- Beneficiary management
- Transaction statements
- Dispute management
- Audit logging
- Basic risk monitoring

## 2. Database Technology

| Component | Technology |
|---|---|
| ORM | SQLAlchemy |
| Development database | SQLite |
| Production-ready option | PostgreSQL |
| Database access | SQLAlchemy ORM |
| Primary key | Integer |
| Monetary values | Decimal |
| Authentication | JWT |

## 3. Database Tables

### 3.1 Users

Stores registered customer and operations-user information.

| Column | Type | Description |
|---|---|---|
| id | Integer | Primary key |
| name | String | User's full name |
| email | String | Unique email address |
| password_hash | String | Hashed password |
| role | String | customer, operations, or admin |
| is_active | Boolean | Account status |
| created_at | DateTime | Account creation timestamp |

**Purpose:** Manages user identities, login credentials, and access roles.

### 3.2 Wallets

Stores wallet information for registered users.

| Column | Type | Description |
|---|---|---|
| id | Integer | Primary key |
| user_id | Integer | Reference to Users |
| currency | String | Wallet currency |
| status | String | Wallet status |
| created_at | DateTime | Wallet creation timestamp |

**Purpose:** Each customer can use a wallet to send and receive simulated payments.

### 3.3 Beneficiaries

Stores recipients added by customers.

| Column | Type | Description |
|---|---|---|
| id | Integer | Primary key |
| owner_id | Integer | User who added the beneficiary |
| beneficiary_user_id | Integer | Recipient user |
| nickname | String | Display name |
| created_at | DateTime | Creation timestamp |

**Purpose:** Allows users to manage recipients for future transfers.

### 3.4 Transfers

Stores payment transfer information.

| Column | Type | Description |
|---|---|---|
| id | Integer | Primary key |
| reference | String | Unique transfer reference |
| sender_wallet_id | Integer | Sender wallet |
| receiver_wallet_id | Integer | Receiver wallet |
| amount | Numeric | Transfer amount |
| currency | String | Currency code |
| status | String | Transfer status |
| idempotency_key | String | Request uniqueness key |
| created_at | DateTime | Transfer timestamp |

**Purpose:** Records wallet-to-wallet transfers and their processing status.

### 3.5 Ledger Entries

Stores debit and credit entries for financial transactions.

| Column | Type | Description |
|---|---|---|
| id | Integer | Primary key |
| transfer_id | Integer | Related transfer, if applicable |
| wallet_id | Integer | Wallet affected, nullable for clearing entries |
| entry_type | String | debit or credit |
| debit | Numeric | Debit amount |
| credit | Numeric | Credit amount |
| description | String | Transaction description |
| created_at | DateTime | Entry timestamp |

**Purpose:** Maintains the financial transaction history using double-entry bookkeeping.

For every completed transaction, the total debit amount should equal the total credit amount.

Example:

| Account | Debit | Credit |
|---|---:|---:|
| Sender wallet | ₹500 | ₹0 |
| Receiver wallet | ₹0 | ₹500 |
| Total | ₹500 | ₹500 |

### 3.6 Audit Logs

Stores important user and system activities.

| Column | Type | Description |
|---|---|---|
| id | Integer | Primary key |
| actor_user_id | Integer | User performing the action |
| action | String | Action performed |
| entity_type | String | Related entity type |
| entity_id | String | Related record ID |
| details | Text | Additional information |
| created_at | DateTime | Event timestamp |

**Purpose:** Helps track sensitive operations for auditing and troubleshooting.

### 3.7 Disputes

Stores customer disputes related to transfers.

| Column | Type | Description |
|---|---|---|
| id | Integer | Primary key |
| transfer_id | Integer | Related transfer |
| user_id | Integer | User raising the dispute |
| reason | String | Dispute reason |
| status | String | Dispute status |
| created_at | DateTime | Creation timestamp |

**Purpose:** Allows customers to report problems with transactions.

### 3.8 Payment Events

Stores simulated payment-provider events.

| Column | Type | Description |
|---|---|---|
| id | Integer | Primary key |
| provider_event_id | String | Provider event identifier |
| event_type | String | Event category |
| processed | Boolean | Processing status |
| created_at | DateTime | Event timestamp |

**Purpose:** Tracks incoming payment events and helps prevent duplicate event processing.

## 4. Entity Relationships

- One user can have one or more wallets.
- One user can create multiple beneficiaries.
- One user can initiate multiple transfers.
- One wallet can participate in multiple transfers.
- One transfer can have multiple ledger entries.
- One user can create multiple disputes.
- One transfer can be associated with disputes.
- Audit logs record activities performed by users.
- Payment events store external or simulated payment notifications.

## 5. Database Relationship Diagram

```text
                 USERS
                   |
          +--------+---------+
          |        |         |
        WALLETS BENEFICIARIES AUDIT_LOGS
          |
          |
       TRANSFERS
          |
          +----------------+
          |                |
     LEDGER_ENTRIES      DISPUTES
          
       PAYMENT_EVENTS
```

## 6. Financial Data Integrity

FinCore follows these basic financial data integrity rules:

1. Transaction amounts must be greater than zero.
2. Wallet balances must not become negative.
3. Every completed transfer must create matching debit and credit entries.
4. Duplicate transfer requests should be identified using idempotency keys.
5. Monetary calculations should use Decimal rather than floating-point values.
6. Transfer and ledger changes should be committed within a database transaction.
7. Completed ledger entries should not be silently modified or deleted.

## 7. Security Considerations

- Passwords are stored as hashes, not plain text.
- JWT tokens are used for authenticated API requests.
- Role-based access controls protect operations endpoints.
- Database queries should be scoped to the authenticated user's data.
- Sensitive activities should be recorded in audit logs.
- Production deployments should use PostgreSQL, database migrations, secure secrets, and appropriate transaction locking.

## 8. Future Enhancements

- PostgreSQL deployment
- Database migrations using Alembic
- Redis caching
- Database transaction locking
- Payment refunds and reversals
- Settlement management
- Signed payment webhooks
- Advanced fraud detection
- Automated reconciliation
- Database backup and recovery

## 9. Conclusion

The FinCore database design provides a foundation for a simulated digital wallet and payment processing platform. It organizes customer information, wallet transactions, ledger records, and operational events into related tables while emphasizing financial consistency, security, and auditability.
