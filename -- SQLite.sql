-- SQLite
SELECT name
FROM sqlite_master
WHERE type = 'table';

SELECT sql
FROM sqlite_master
WHERE type = 'table'
AND sql IS NOT NULL;

SELECT sql
FROM sqlite_master
WHERE type = 'table'
AND sql IS NOT NULL;


.schema users
.schema history
SELECT * FROM users;
SELECT * FROM history;

CREATE TABLE user_backup (
    backup_id INTEGER PRIMARY KEY AUTOINCREMENT,
    original_user_id INTEGER NOT NULL,
    name VARCHAR NOT NULL,
    email VARCHAR NOT NULL,
    gender VARCHAR,
    deleted_at DATETIME NOT NULL,
    backup_reason VARCHAR,
    restore_status VARCHAR DEFAULT 'Archived'
);

.schema user_backup;
INSERT INTO user_backup
(original_user_id, name, email, gender,
 deleted_at, backup_reason, restore_status)
VALUES
(7, 'Rahul Shah', 'rahul@example.com', 'Male',
 '2026-12-15 10:30:00', 'User requested deletion', 'Archived'),

(8, 'Neha Patel', 'neha@example.com', 'Female',
 '2026-12-16 14:20:00', 'Account inactive', 'Archived'),

(9, 'Test User', 'test@example.com', 'Other',
 '2026-12-17 09:15:00', 'Testing', 'Restored');

 drop table user_backup;

ALTER TABLE users
ADD COLUMN role VARCHAR NOT NULL DEFAULT 'user';

ALTER TABLE users
ADD COLUMN is_deleted INTEGER NOT NULL DEFAULT 0;

ALTER TABLE users
ADD COLUMN deleted_at DATETIME;

ALTER TABLE users
ADD COLUMN created_at DATETIME DEFAULT CURRENT_TIMESTAMP;

UPDATE users
SET role = 'admin'
WHERE email = 'admin@gmail.com';

CREATE TABLE user_backup (
    backup_id INTEGER PRIMARY KEY AUTOINCREMENT,
    original_user_id INTEGER NOT NULL,
    name VARCHAR NOT NULL,
    email VARCHAR NOT NULL,
    gender VARCHAR,
    deleted_at DATETIME NOT NULL,
    backup_reason VARCHAR,
    restore_status VARCHAR DEFAULT 'Archived'
);

CREATE TABLE history_backup (
    backup_id INTEGER PRIMARY KEY AUTOINCREMENT,
    original_history_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    deleted_by_user_id INTEGER,
    deleted_by_role VARCHAR,
    email VARCHAR,
    image_data VARCHAR,
    confidence FLOAT,
    detected_at DATETIME,
    archived_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    backup_reason VARCHAR,
    restore_status VARCHAR DEFAULT 'Archived',

    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (deleted_by_user_id) REFERENCES users(id)
);

ALTER TABLE history
ADD COLUMN user_id INTEGER REFERENCES users(id);

UPDATE history
SET user_id = (
    SELECT users.id
    FROM users
    WHERE users.email = history.email
);

ALTER TABLE users
ADD COLUMN created_at DATETIME;


UPDATE users
SET created_at = CURRENT_TIMESTAMP
WHERE created_at IS NULL;

.schema users
.schema history


BEGIN TRANSACTION;

-- ==========================================
-- 1. UPDATE EXISTING HISTORY TABLE
-- ==========================================

ALTER TABLE history
ADD COLUMN user_id INTEGER REFERENCES users(id);

-- Connect existing history records to their owners
UPDATE history
SET user_id = (
    SELECT users.id
    FROM users
    WHERE users.email = history.email
)
WHERE user_id IS NULL;

-- ==========================================
-- 2. SET ADMIN ROLE
-- ==========================================

UPDATE users
SET role = 'admin'
WHERE email = 'admin@gmail.com';

-- ==========================================
-- 3. USER BACKUP TABLE
-- ==========================================

CREATE TABLE IF NOT EXISTS user_backup (
    backup_id INTEGER PRIMARY KEY AUTOINCREMENT,
    original_user_id INTEGER NOT NULL,
    name VARCHAR NOT NULL,
    email VARCHAR NOT NULL,
    gender VARCHAR,
    created_at DATETIME,
    deleted_at DATETIME NOT NULL,
    deleted_by_user_id INTEGER,
    deleted_by_role VARCHAR,
    backup_reason VARCHAR,
    restore_status VARCHAR DEFAULT 'Archived'
);

-- ==========================================
-- 4. HISTORY BACKUP TABLE
-- ==========================================

CREATE TABLE IF NOT EXISTS history_backup (
    backup_id INTEGER PRIMARY KEY AUTOINCREMENT,
    original_history_id INTEGER NOT NULL,
    user_id INTEGER,
    deleted_by_user_id INTEGER,
    deleted_by_role VARCHAR,
    email VARCHAR,
    image_data VARCHAR,
    confidence FLOAT,
    detected_at DATETIME,
    archived_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    backup_reason VARCHAR,
    restore_status VARCHAR DEFAULT 'Archived'
);

-- ==========================================
-- 5. ADMIN ACTIVITY TABLE
-- ==========================================

CREATE TABLE IF NOT EXISTS admin_activity (
    activity_id INTEGER PRIMARY KEY AUTOINCREMENT,
    admin_id INTEGER NOT NULL,
    action VARCHAR NOT NULL,
    target_type VARCHAR,
    target_id INTEGER,
    activity_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    details VARCHAR
);

-- ==========================================
-- 6. INDEXES FOR BETTER PERFORMANCE
-- ==========================================

CREATE INDEX IF NOT EXISTS
idx_history_user_id ON history(user_id);

CREATE INDEX IF NOT EXISTS
idx_history_backup_user_id ON history_backup(user_id);

CREATE INDEX IF NOT EXISTS
idx_user_backup_email ON user_backup(email);

CREATE INDEX IF NOT EXISTS
idx_admin_activity_admin_id ON admin_activity(admin_id);

COMMIT;

SELECT name
FROM sqlite_master
WHERE type = 'table'
ORDER BY name;

PRAGMA table_info(users);
PRAGMA table_info(history);
PRAGMA table_info(user_backup);
PRAGMA table_info(history_backup);
PRAGMA table_info(admin_activity);
SELECT id, email, user_id
FROM history;

UPDATE users
SET created_at = CURRENT_TIMESTAMP
WHERE created_at IS NULL;

SELECT id, name, email, role
FROM users;

PRAGMA foreign_key_list(history);

SELECT *
FROM history
WHERE user_id IS NULL;


SELECT *
FROM history_backup;