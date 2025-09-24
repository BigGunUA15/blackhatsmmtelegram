-- База данных BlackHatSMM (существующая схема)
-- Этот файл показывает структуру БД для справки

-- ================================
-- ROLES
-- ================================
CREATE TABLE roles (
  id   BIGSERIAL PRIMARY KEY,
  name VARCHAR(32) NOT NULL,
  CONSTRAINT uq_role_name UNIQUE (name)
);

-- ================================
-- USERS
-- ================================
CREATE TABLE users (
  id         BIGSERIAL PRIMARY KEY,
  email      VARCHAR(254)  NOT NULL,
  password   VARCHAR(255)  NOT NULL,
  enabled    BOOLEAN       NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ   NOT NULL DEFAULT NOW(),
  telegram_id BIGINT UNIQUE, -- Добавляется ботом
  CONSTRAINT uq_user_email UNIQUE (email)
);

-- ================================
-- USER_ROLES (Many-to-Many)
-- ================================
CREATE TABLE user_roles (
  user_id BIGINT NOT NULL,
  role_id BIGINT NOT NULL,
  CONSTRAINT pk_user_roles PRIMARY KEY (user_id, role_id),
  CONSTRAINT fk_user_roles_user
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_user_roles_role
    FOREIGN KEY (role_id) REFERENCES roles(id) ON DELETE CASCADE
);

-- ================================
-- CLIENT_PROFILES (1-1 с users)
-- ================================
CREATE TABLE client_profiles (
  id      BIGSERIAL PRIMARY KEY,
  user_id BIGINT NOT NULL,
  CONSTRAINT fk_client_profile_user
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT uq_client_profiles_user UNIQUE (user_id)
);

-- ================================
-- SUBSCRIPTIONS (1-1 с client_profiles)
-- ================================
CREATE TABLE subscriptions (
  id        BIGSERIAL PRIMARY KEY,
  plan      VARCHAR(16) NOT NULL,
  start_at  TIMESTAMPTZ NOT NULL,
  end_at    TIMESTAMPTZ NULL,
  client_id BIGINT      NOT NULL,
  CONSTRAINT fk_subscription_client
    FOREIGN KEY (client_id) REFERENCES client_profiles(id) ON DELETE CASCADE,
  CONSTRAINT uq_subscription_client UNIQUE (client_id),
  CONSTRAINT chk_subscription_plan CHECK (plan IN ('SILVER','GOLD','PLATINUM'))
);

-- ================================
-- MESSAGE (MessageFromClient)
-- ================================
CREATE TABLE message (
  id            BIGSERIAL PRIMARY KEY,
  name          VARCHAR(50)  NOT NULL,
  email         VARCHAR(254) NOT NULL,
  message       VARCHAR(254) NOT NULL,
  telegram_name VARCHAR(255) NOT NULL,
  subject       VARCHAR(255) NOT NULL,
  is_read       BOOLEAN      NOT NULL DEFAULT FALSE
);

-- ================================
-- REDDIT_ACCOUNTS (Many-to-One -> client_profiles)
-- ================================
CREATE TABLE reddit_accounts (
  id        BIGSERIAL PRIMARY KEY,
  username  VARCHAR(64) NOT NULL,
  client_id BIGINT      NOT NULL,
  CONSTRAINT fk_reddit_account_client
    FOREIGN KEY (client_id) REFERENCES client_profiles(id) ON DELETE CASCADE,
  CONSTRAINT uq_client_username UNIQUE (client_id, username)
);

-- ================================
-- VA (VAs; Many-to-One -> client_profiles)
-- ================================
CREATE TABLE va (
  id          BIGSERIAL PRIMARY KEY,
  full_name   VARCHAR(255) NOT NULL,
  email       VARCHAR(255),
  note        VARCHAR(500),
  active      BOOLEAN      NOT NULL DEFAULT TRUE,
  created_at  TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
  client_id   BIGINT       NOT NULL,
  telegram_id BIGINT UNIQUE, -- Добавляется ботом
  CONSTRAINT fk_va_client
    FOREIGN KEY (client_id) REFERENCES client_profiles(id) ON DELETE CASCADE
);

-- ================================
-- VA_REDDIT_ACCOUNTS (Many-to-Many)
-- ================================
CREATE TABLE va_reddit_accounts (
  va_id      BIGINT NOT NULL,
  account_id BIGINT NOT NULL,
  CONSTRAINT pk_va_reddit_accounts PRIMARY KEY (va_id, account_id),
  CONSTRAINT fk_va_acc_va
    FOREIGN KEY (va_id)      REFERENCES va(id)              ON DELETE CASCADE,
  CONSTRAINT fk_va_acc_account
    FOREIGN KEY (account_id) REFERENCES reddit_accounts(id) ON DELETE CASCADE
);
