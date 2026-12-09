-- ==========================================================
-- Customer Risk & Spend Analytics Platform
-- Schema Definition & Relational Integrity Constraints
-- ==========================================================

DROP TABLE IF EXISTS spend_analytics CASCADE;
DROP TABLE IF EXISTS customers CASCADE;

-- 1. Customers Table (Demographic Entity)
CREATE TABLE customers (
    customer_id INT PRIMARY KEY,
    age INT NOT NULL CHECK (age >= 18),
    gender VARCHAR(20),
    education_level VARCHAR(50),
    marital_status VARCHAR(50),
    annual_income NUMERIC(12, 2) NOT NULL CHECK (annual_income >= 0),
    employment_status VARCHAR(50)
);

-- 2. Spend Analytics Table (Financial Performance & Risk Entity)
CREATE TABLE spend_analytics (
    analysis_id SERIAL PRIMARY KEY,
    customer_id INT UNIQUE NOT NULL,
    credit_score INT NOT NULL CHECK (credit_score BETWEEN 300 AND 850),
    monthly_spend NUMERIC(12, 2) NOT NULL CHECK (monthly_spend >= 0),
    debt_to_income_ratio NUMERIC(5, 4) NOT NULL CHECK (debt_to_income_ratio >= 0.0),
    late_payments INT DEFAULT 0 CHECK (late_payments >= 0),
    is_defaulted INT DEFAULT 0 CHECK (is_defaulted IN (0, 1)),
    risk_cluster INT,
    risk_label VARCHAR(50),
    CONSTRAINT fk_customer
        FOREIGN KEY (customer_id)
        REFERENCES customers (customer_id)
        ON DELETE CASCADE
);

-- Indices for analytical query optimization
CREATE INDEX idx_customers_income ON customers(annual_income);
CREATE INDEX idx_spend_credit_spend ON spend_analytics(credit_score, monthly_spend);
CREATE INDEX idx_spend_risk_label ON spend_analytics(risk_label);
