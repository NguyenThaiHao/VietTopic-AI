
# ==========================================================
# CẤU HÌNH VÀ KHỞI TẠO CƠ SỞ DỮ LIỆU SQLITE
# ==========================================================

import sqlite3

from pathlib import Path
from contextlib import contextmanager


# ==========================================================
# 1. CẤU HÌNH ĐƯỜNG DẪN
# ==========================================================

PROJECT_DIR = Path(__file__).resolve().parents[2]

DATABASE_DIR = PROJECT_DIR / "app" / "database"

DATABASE_PATH = DATABASE_DIR / "topic_classification.db"

DATABASE_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================================
# 2. KẾT NỐI CƠ SỞ DỮ LIỆU
# ==========================================================

def get_connection(db_path=None):

    path = db_path if db_path is not None else DATABASE_PATH

    connection = sqlite3.connect(
        str(path),
        timeout=30
    )

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    connection.execute("PRAGMA busy_timeout = 30000")

    return connection


# ==========================================================
# 3. QUẢN LÝ GIAO DỊCH
# ==========================================================

@contextmanager
def database_session(db_path=None):

    connection = get_connection(db_path)

    try:

        yield connection

        connection.commit()

    except Exception:

        connection.rollback()

        raise

    finally:

        connection.close()


# ==========================================================
# 4. KHỞI TẠO CƠ SỞ DỮ LIỆU
# ==========================================================

def init_database(db_path=None):

    with database_session(db_path) as connection:

        connection.execute("PRAGMA journal_mode = WAL")

        connection.executescript("""

            CREATE TABLE IF NOT EXISTS prediction_history (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                request_id TEXT NOT NULL,

                original_text TEXT NOT NULL,

                cleaned_text TEXT NOT NULL,

                segmented_text TEXT NOT NULL,

                model_key TEXT NOT NULL,

                model_name TEXT NOT NULL,

                model_type TEXT,

                label_id INTEGER NOT NULL,

                label TEXT NOT NULL,

                topic TEXT NOT NULL,

                score REAL NOT NULL,

                score_type TEXT NOT NULL,

                probability_percent REAL,

                character_count INTEGER DEFAULT 0,

                word_count INTEGER DEFAULT 0,

                token_count INTEGER,

                processing_time REAL DEFAULT 0,

                prediction_mode TEXT NOT NULL
                    DEFAULT 'single',

                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,

                CHECK (
                    score_type IN (
                        'probability',
                        'decision_score'
                    )
                ),

                CHECK (
                    prediction_mode IN (
                        'single',
                        'compare',
                        'batch'
                    )
                )

            );


            CREATE TABLE IF NOT EXISTS prediction_details (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                prediction_id INTEGER NOT NULL,

                rank INTEGER NOT NULL,

                label_id INTEGER NOT NULL,

                label TEXT NOT NULL,

                topic TEXT NOT NULL,

                score REAL NOT NULL,

                score_type TEXT NOT NULL,

                probability_percent REAL,

                FOREIGN KEY (prediction_id)

                    REFERENCES prediction_history(id)

                    ON DELETE CASCADE,

                UNIQUE (prediction_id, rank)

            );


            CREATE INDEX IF NOT EXISTS idx_history_topic

            ON prediction_history(topic);


            CREATE INDEX IF NOT EXISTS idx_history_model

            ON prediction_history(model_key);


            CREATE INDEX IF NOT EXISTS idx_history_created_at

            ON prediction_history(created_at);


            CREATE INDEX IF NOT EXISTS idx_history_request

            ON prediction_history(request_id);


            CREATE INDEX IF NOT EXISTS idx_details_prediction

            ON prediction_details(prediction_id);

        """)

    return True


# ==========================================================
# 5. KIỂM TRA CƠ SỞ DỮ LIỆU
# ==========================================================

def check_database(db_path=None):

    path = Path(
        db_path if db_path is not None else DATABASE_PATH
    )

    with database_session(path) as connection:

        tables = connection.execute("""

            SELECT name

            FROM sqlite_master

            WHERE type = 'table'

            AND name NOT LIKE 'sqlite_%'

            ORDER BY name

        """).fetchall()

        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        foreign_key_errors = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

    return {

        "database_path": str(path),

        "exists": path.exists(),

        "tables": [
            row["name"] for row in tables
        ],

        "integrity": integrity,

        "foreign_key_errors": len(foreign_key_errors),

        "size_kb": round(
            path.stat().st_size / 1024,
            2
        ) if path.exists() else 0

    }


# ==========================================================
# 6. CHẠY KHỞI TẠO TRỰC TIẾP
# ==========================================================

if __name__ == "__main__":

    init_database()

    status = check_database()

    print("=" * 65)

    print("KHỞI TẠO CƠ SỞ DỮ LIỆU SQLITE")

    print("=" * 65)

    for key, value in status.items():

        print(f"{key}: {value}")

    print("\nKHỞI TẠO DATABASE THÀNH CÔNG!")

    print("=" * 65)
