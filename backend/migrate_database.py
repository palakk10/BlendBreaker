
import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "blendbreaker.db"


def get_columns(cursor, table_name):
    cursor.execute(f"PRAGMA table_info({table_name})")
    return {
        row[1] for row in cursor.fetchall()
    }


def add_column_if_missing(
    cursor,
    table_name,
    column_name,
    column_definition
):
    columns = get_columns(cursor, table_name)

    if column_name not in columns:
        cursor.execute(
            f"ALTER TABLE {table_name} "
            f"ADD COLUMN {column_name} {column_definition}"
        )
        print(f"Added: {table_name}.{column_name}")
    else:
        print(f"Already exists: {table_name}.{column_name}")


def migrate():
    if not DB_PATH.exists():
        print("Database not found:", DB_PATH)
        return

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    try:
        # -------------------------------
        # USERS TABLE
        # -------------------------------

        add_column_if_missing(
            cursor, "users", "role",
            "VARCHAR DEFAULT 'user'"
        )

        add_column_if_missing(
            cursor, "users", "is_deleted",
            "INTEGER NOT NULL DEFAULT 0"
        )

        add_column_if_missing(
            cursor, "users", "deleted_at",
            "DATETIME"
        )

        add_column_if_missing(
            cursor, "users", "created_at",
            "DATETIME"
        )

        cursor.execute("""
            UPDATE users
            SET role = 'user'
            WHERE role IS NULL OR role = ''
        """)

        cursor.execute("""
            UPDATE users
            SET is_deleted = 0
            WHERE is_deleted IS NULL
        """)

        cursor.execute("""
            UPDATE users
            SET created_at = CURRENT_TIMESTAMP
            WHERE created_at IS NULL
        """)

        # -------------------------------
        # HISTORY TABLE
        # -------------------------------

        add_column_if_missing(
            cursor, "history", "user_id",
            "INTEGER"
        )

        add_column_if_missing(
            cursor, "history", "prediction_type",
            "VARCHAR"
        )

        add_column_if_missing(
            cursor, "history", "original_image_data",
            "TEXT"
        )

        add_column_if_missing(
            cursor, "history", "result_image_data",
            "TEXT"
        )

        add_column_if_missing(
            cursor, "history", "mask_data",
            "TEXT"
        )

        add_column_if_missing(
            cursor, "history", "bounding_box",
            "TEXT"
        )

        # Map existing history records to users.
        cursor.execute("""
            UPDATE history
            SET user_id = (
                SELECT users.id
                FROM users
                WHERE users.email = history.email
            )
            WHERE user_id IS NULL
        """)

        # -------------------------------
        # HISTORY BACKUP TABLE
        # -------------------------------

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS history_backup (
                backup_id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_history_id INTEGER NOT NULL,
                user_id INTEGER,
                deleted_by_user_id INTEGER,
                deleted_by_role VARCHAR,
                email VARCHAR,
                image_data TEXT,
                confidence FLOAT,
                detected_at DATETIME,
                archived_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                backup_reason VARCHAR,
                restore_status VARCHAR DEFAULT 'Archived'
            )
        """)

        add_column_if_missing(
            cursor, "history_backup", "prediction_type",
            "VARCHAR"
        )

        add_column_if_missing(
            cursor, "history_backup", "original_image_data",
            "TEXT"
        )

        add_column_if_missing(
            cursor, "history_backup", "result_image_data",
            "TEXT"
        )

        add_column_if_missing(
            cursor, "history_backup", "mask_data",
            "TEXT"
        )

        add_column_if_missing(
            cursor, "history_backup", "bounding_box",
            "TEXT"
        )

        # -------------------------------
        # USER BACKUP TABLE
        # -------------------------------

        cursor.execute("""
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
            )
        """)

        # -------------------------------
        # ADMIN ACTIVITY TABLE
        # -------------------------------

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS admin_activity (
                activity_id INTEGER PRIMARY KEY AUTOINCREMENT,
                admin_id INTEGER NOT NULL,
                action VARCHAR NOT NULL,
                target_type VARCHAR,
                target_id INTEGER,
                activity_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                details TEXT
            )
        """)

        # -------------------------------
        # RESTORE REQUEST TABLE
        # -------------------------------

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS history_restore_requests (
                request_id INTEGER PRIMARY KEY AUTOINCREMENT,
                backup_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                request_status VARCHAR NOT NULL DEFAULT 'Pending',
                requested_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                reviewed_by INTEGER,
                reviewed_at DATETIME,
                admin_remarks TEXT,
                FOREIGN KEY (backup_id)
                    REFERENCES history_backup(backup_id),
                FOREIGN KEY (user_id)
                    REFERENCES users(id)
            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_history_restore_status
            ON history_restore_requests(request_status)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_history_backup_user
            ON history_backup(user_id)
        """)

        connection.commit()

        print("\nDatabase migration completed.")
        print("Existing records have been preserved.")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    migrate()
