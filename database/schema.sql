-- Schéma Floussi (SQLite).
-- Montants stockés en centimes (entiers positifs). Dates au format ISO AAAA-MM-JJ.
-- Toutes les données sont rattachées à un utilisateur (user_id).

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    email           TEXT    NOT NULL UNIQUE COLLATE NOCASE,
    name            TEXT    NOT NULL,
    profile         TEXT    NOT NULL CHECK (profile IN ('student', 'individual', 'business')),
    password_hash   TEXT,
    is_demo         INTEGER NOT NULL DEFAULT 0 CHECK (is_demo IN (0, 1)),
    plan            TEXT    NOT NULL DEFAULT 'free' CHECK (plan IN ('free', 'premium')),
    created_at      TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS transactions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    type            TEXT    NOT NULL CHECK (type IN ('income', 'expense')),
    amount_cents    INTEGER NOT NULL CHECK (amount_cents > 0),
    category        TEXT    NOT NULL,
    occurred_on     TEXT    NOT NULL,
    description     TEXT    NOT NULL DEFAULT '',
    created_at      TEXT    NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_transactions_user_date ON transactions (user_id, occurred_on);

CREATE TABLE IF NOT EXISTS planned_transactions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    type            TEXT    NOT NULL CHECK (type IN ('income', 'expense')),
    amount_cents    INTEGER NOT NULL CHECK (amount_cents > 0),
    category        TEXT    NOT NULL,
    planned_on      TEXT    NOT NULL,
    description     TEXT    NOT NULL DEFAULT '',
    status          TEXT    NOT NULL DEFAULT 'planned' CHECK (status IN ('planned', 'done', 'cancelled')),
    created_at      TEXT    NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_planned_user_date ON planned_transactions (user_id, planned_on);

CREATE TABLE IF NOT EXISTS budgets (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    category        TEXT    NOT NULL,
    month           TEXT    NOT NULL CHECK (month GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]'),
    planned_cents   INTEGER NOT NULL CHECK (planned_cents > 0),
    UNIQUE (user_id, category, month)
);

CREATE TABLE IF NOT EXISTS financial_goals (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    name            TEXT    NOT NULL,
    target_cents    INTEGER NOT NULL CHECK (target_cents > 0),
    saved_cents     INTEGER NOT NULL DEFAULT 0 CHECK (saved_cents >= 0),
    deadline        TEXT    NOT NULL,
    created_at      TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS conversation_history (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    role            TEXT    NOT NULL CHECK (role IN ('user', 'assistant')),
    content         TEXT    NOT NULL,
    created_at      TEXT    NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_conversation_user ON conversation_history (user_id, id);

-- Compteur mensuel de questions à l'assistant (quota Free). Séparé de
-- l'historique pour qu'effacer la conversation ne réinitialise pas le quota.
CREATE TABLE IF NOT EXISTS ai_usage (
    user_id         INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    month           TEXT    NOT NULL CHECK (month GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]'),
    questions       INTEGER NOT NULL DEFAULT 0 CHECK (questions >= 0),
    PRIMARY KEY (user_id, month)
);

-- Carte interne Floussi (e-wallet). Il ne s'agit pas d'une carte bancaire :
-- aucun PAN, CVV, PIN ou IBAN n'est stocké. Les recharges PayPal et les achats
-- de la boutique sont des simulations dans cette version.
CREATE TABLE IF NOT EXISTS wallets (
    user_id         INTEGER PRIMARY KEY REFERENCES users (id) ON DELETE CASCADE,
    balance_cents   INTEGER NOT NULL DEFAULT 0 CHECK (balance_cents >= 0),
    created_at      TEXT    NOT NULL DEFAULT (datetime('now')),
    updated_at      TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS wallet_cards (
    id                      INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id                 INTEGER NOT NULL UNIQUE REFERENCES users (id) ON DELETE CASCADE,
    matricule               TEXT    NOT NULL UNIQUE,
    first_name              TEXT    NOT NULL,
    last_name               TEXT    NOT NULL,
    issued_on               TEXT    NOT NULL,
    expires_on              TEXT    NOT NULL,
    status                  TEXT    NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'frozen')),
    design                  TEXT    NOT NULL DEFAULT 'petrol',
    monthly_fee_cents       INTEGER NOT NULL DEFAULT 500 CHECK (monthly_fee_cents >= 0),
    last_fee_charged_on     TEXT,
    created_at              TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS wallet_transactions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    kind            TEXT    NOT NULL CHECK (kind IN ('topup', 'purchase', 'fee')),
    amount_cents    INTEGER NOT NULL CHECK (amount_cents > 0),
    label           TEXT    NOT NULL,
    category        TEXT    NOT NULL DEFAULT '',
    occurred_on     TEXT    NOT NULL,
    created_at      TEXT    NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_wallet_tx_user_date ON wallet_transactions (user_id, occurred_on);
