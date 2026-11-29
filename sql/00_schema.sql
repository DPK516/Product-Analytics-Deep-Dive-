-- 00_schema.sql : database + raw tables (MySQL 8.0)
CREATE DATABASE IF NOT EXISTS lokal_analytics CHARACTER SET utf8mb4;
USE lokal_analytics;

DROP TABLE IF EXISTS experiment_assignments;
DROP TABLE IF EXISTS user_activity_daily;
DROP TABLE IF EXISTS sessions;
DROP TABLE IF EXISTS events_clean;
DROP TABLE IF EXISTS events;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    user_id            INT PRIMARY KEY,
    signup_date        DATE NOT NULL,
    device_tier        VARCHAR(10) NOT NULL,   -- low / mid / high
    city_tier          VARCHAR(10) NOT NULL,   -- tier2 / tier3 / tier4
    language           VARCHAR(5)  NOT NULL,   -- hi, te, ta, kn, mr, bn
    acquisition_source VARCHAR(20) NOT NULL,   -- organic / whatsapp_share / paid_ads / referral
    INDEX idx_signup (signup_date)
);

-- Raw event log. Intentionally contains a small share of duplicate events.
CREATE TABLE events (
    event_id     BIGINT PRIMARY KEY,
    user_id      INT NOT NULL,
    session_id   INT NOT NULL,
    event_ts     DATETIME NOT NULL,
    event_name   VARCHAR(30) NOT NULL,
    job_category VARCHAR(30) NULL
);

CREATE TABLE experiment_assignments (
    user_id         INT NOT NULL,
    experiment_name VARCHAR(50) NOT NULL,
    variant         VARCHAR(10) NOT NULL,      -- control / treatment
    assigned_date   DATE NOT NULL,
    PRIMARY KEY (user_id, experiment_name)
);
