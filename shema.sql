
-- =====================================================
-- FinCore Database Schema
-- Database: SQLite
-- =====================================================

PRAGMA foreign_keys = ON;

-- 1. USERS TABLE
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(150) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(30) NOT NULL DEFAULT 'customer'
        CHECK (role IN ('customer', 'operations', 'admin')),
    is_active BOOLEAN NOT NULL DEFAULT 1,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 2. WALLETS TABLE
CREATE TABLE IF NOT EXISTS wallets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    currency VARCHAR(10) NOT NULL DEFAULT 'INR',
    status VARCHAR(30) NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id),
    UNIQUE (user_id, currency)
);

-- 3. BENEFICIARIES TABLE
CREATE TABLE IF NOT EXISTS beneficiaries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id INTEGER NOT NULL,
    beneficiary_user_id INTEGER NOT NULL,
    nickname VARCHAR(100),
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (owner_id) REFERENCES users(id),
    FOREIGN KEY (beneficiary_user_id) REFERENCES users(id),
    UNIQUE (owner_id, beneficiary_user_id)
);

-- 4. TRANSFERS TABLE
CREATE TABLE IF NOT EXISTS transfers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reference VARCHAR(100) NOT NULL UNIQUE,
    sender_wallet_id INTEGER NOT NULL,
    receiver_wallet_id INTEGER NOT NULL,
    amount NUMERIC NOT NULL CHECK (amount > 0),
    currency VARCHAR(10) NOT NULL DEFAULT 'INR',
    status VARCHAR(30) NOT NULL DEFAULT 'completed',
    idempotency_key VARCHAR(255) UNIQUE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (sender_wallet_id) REFERENCES wallets(id),
    FOREIGN KEY (receiver_wallet_id) REFERENCES wallets(id)
);

-- 5. LEDGER ENTRIES TABLE
CREATE TABLE IF NOT EXISTS ledger_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transfer_id INTEGER,
    wallet_id INTEGER,
    entry_type VARCHAR(20) NOT NULL
        CHECK (entry_type IN ('debit', 'credit')),
    debit NUMERIC NOT NULL DEFAULT 0 CHECK (debit >= 0),
    credit NUMERIC NOT NULL DEFAULT 0 CHECK (credit >= 0),
    description TEXT,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (transfer_id) REFERENCES transfers(id),
    FOREIGN KEY (wallet_id) REFERENCES wallets(id),

    CHECK (
        (entry_type = 'debit' AND debit > 0 AND credit = 0)
        OR
        (entry_type = 'credit' AND credit > 0 AND debit = 0)
    )
);

-- 6. AUDIT LOGS TABLE
CREATE TABLE IF NOT EXISTS audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    actor_user_id INTEGER,
    action VARCHAR(100) NOT NULL,
    entity_type VARCHAR(100),
    entity_id VARCHAR(100),
    details TEXT,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (actor_user_id) REFERENCES users(id)
);

-- 7. DISPUTES TABLE
CREATE TABLE IF NOT EXISTS disputes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transfer_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    reason TEXT NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'open',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (transfer_id) REFERENCES transfers(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- 8. PAYMENT EVENTS TABLE
CREATE TABLE IF NOT EXISTS payment_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    provider_event_id VARCHAR(255) NOT NULL UNIQUE,
    event_type VARCHAR(100) NOT NULL,
    processed BOOLEAN NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================
-- INDEXES
-- =====================================================

CREATE INDEX IF NOT EXISTS idx_wallets_user_id
ON wallets(user_id);

CREATE INDEX IF NOT EXISTS idx_beneficiaries_owner_id
ON beneficiaries(owner_id);

CREATE INDEX IF NOT EXISTS idx_transfers_sender
ON transfers(sender_wallet_id);

CREATE INDEX IF NOT EXISTS idx_transfers_receiver
ON transfers(receiver_wallet_id);

CREATE INDEX IF NOT EXISTS idx_ledger_wallet
ON ledger_entries(wallet_id);

CREATE INDEX IF NOT EXISTS idx_ledger_transfer
ON ledger_entries(transfer_id);

CREATE INDEX IF NOT EXISTS idx_audit_actor
ON audit_logs(actor_user_id);

CREATE INDEX IF NOT EXISTS idx_disputes_user
ON disputes(user_id);

-- =====================================================
-- END OF SCHEMA
-- =====================================================
