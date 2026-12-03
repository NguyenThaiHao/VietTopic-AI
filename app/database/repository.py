
# ==========================================================
# MODULE QUẢN LÝ DỮ LIỆU PHÂN LOẠI
# ==========================================================

import uuid

from app.database.db import database_session


# ==========================================================
# 1. LƯU MỘT KẾT QUẢ DỰ ĐOÁN
# ==========================================================

def _insert_prediction(
    connection,
    result,
    prediction_mode,
    request_id
):

    cursor = connection.execute("""

        INSERT INTO prediction_history (

            request_id,
            original_text,
            cleaned_text,
            segmented_text,
            model_key,
            model_name,
            model_type,
            label_id,
            label,
            topic,
            score,
            score_type,
            probability_percent,
            character_count,
            word_count,
            token_count,
            processing_time,
            prediction_mode

        )

        VALUES (
            ?, ?, ?, ?, ?, ?, ?, ?, ?,
            ?, ?, ?, ?, ?, ?, ?, ?, ?
        )

    """, (

        request_id,

        result["original_text"],

        result["cleaned_text"],

        result["segmented_text"],

        result["model_key"],

        result["model_name"],

        result.get("model_type"),

        result["label_id"],

        result["label"],

        result["topic"],

        result["score"],

        result["score_type"],

        result.get("probability_percent"),

        result.get("character_count", 0),

        result.get("word_count", 0),

        result.get("token_count"),

        result.get("processing_time", 0),

        prediction_mode

    ))

    prediction_id = cursor.lastrowid

    for rank, item in enumerate(
        result.get("top_predictions", []),
        start=1
    ):

        connection.execute("""

            INSERT INTO prediction_details (

                prediction_id,
                rank,
                label_id,
                label,
                topic,
                score,
                score_type,
                probability_percent

            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?)

        """, (

            prediction_id,

            rank,

            item["label_id"],

            item["label"],

            item["topic"],

            item["score"],

            item["score_type"],

            item.get("probability_percent")

        ))

    return prediction_id


def save_prediction(
    result,
    prediction_mode="single",
    request_id=None,
    db_path=None
):

    if not result.get("success"):

        raise ValueError(
            "Không thể lưu kết quả dự đoán thất bại."
        )

    request_id = request_id or str(uuid.uuid4())

    with database_session(db_path) as connection:

        return _insert_prediction(

            connection,

            result,

            prediction_mode,

            request_id

        )


# ==========================================================
# 2. LƯU NHIỀU KẾT QUẢ
# ==========================================================

def save_multiple_predictions(
    results,
    prediction_mode="batch",
    db_path=None
):

    request_id = str(uuid.uuid4())

    prediction_ids = []

    with database_session(db_path) as connection:

        for result in results:

            if result.get("success"):

                prediction_id = _insert_prediction(

                    connection,

                    result,

                    prediction_mode,

                    request_id

                )

                prediction_ids.append(prediction_id)

    return {

        "request_id": request_id,

        "saved_count": len(prediction_ids),

        "prediction_ids": prediction_ids

    }


# ==========================================================
# 3. LẤY LỊCH SỬ PHÂN LOẠI
# ==========================================================

def get_history(
    page=1,
    page_size=20,
    keyword=None,
    model_key=None,
    topic=None,
    db_path=None
):

    page = max(1, int(page))

    page_size = max(1, min(int(page_size), 100))

    offset = (page - 1) * page_size

    conditions = []

    parameters = []

    if keyword:

        conditions.append(
            "original_text LIKE ?"
        )

        parameters.append(f"%{keyword}%")

    if model_key:

        conditions.append("model_key = ?")

        parameters.append(model_key)

    if topic:

        conditions.append("topic = ?")

        parameters.append(topic)

    where_clause = ""

    if conditions:

        where_clause = (
            " WHERE " + " AND ".join(conditions)
        )

    with database_session(db_path) as connection:

        total = connection.execute(

            "SELECT COUNT(*) FROM prediction_history"

            + where_clause,

            parameters

        ).fetchone()[0]

        rows = connection.execute(

            "SELECT * FROM prediction_history"

            + where_clause

            + " ORDER BY id DESC LIMIT ? OFFSET ?",

            parameters + [page_size, offset]

        ).fetchall()

    return {

        "items": [dict(row) for row in rows],

        "total": total,

        "page": page,

        "page_size": page_size,

        "total_pages": (
            total + page_size - 1
        ) // page_size

    }


# ==========================================================
# 4. XEM CHI TIẾT KẾT QUẢ
# ==========================================================

def get_prediction_detail(
    prediction_id,
    db_path=None
):

    with database_session(db_path) as connection:

        row = connection.execute("""

            SELECT *

            FROM prediction_history

            WHERE id = ?

        """, (prediction_id,)).fetchone()

        if row is None:

            return None

        details = connection.execute("""

            SELECT *

            FROM prediction_details

            WHERE prediction_id = ?

            ORDER BY rank ASC

        """, (prediction_id,)).fetchall()

    result = dict(row)

    result["top_predictions"] = [

        dict(item) for item in details

    ]

    return result


# ==========================================================
# 5. XÓA MỘT KẾT QUẢ
# ==========================================================

def delete_prediction(
    prediction_id,
    db_path=None
):

    with database_session(db_path) as connection:

        cursor = connection.execute("""

            DELETE FROM prediction_history

            WHERE id = ?

        """, (prediction_id,))

        return cursor.rowcount > 0


# ==========================================================
# 6. XÓA TOÀN BỘ LỊCH SỬ
# ==========================================================

def clear_history(db_path=None):

    with database_session(db_path) as connection:

        cursor = connection.execute(
            "DELETE FROM prediction_history"
        )

        return cursor.rowcount


# ==========================================================
# 7. THỐNG KÊ DASHBOARD
# ==========================================================

def get_statistics(db_path=None):

    with database_session(db_path) as connection:

        overview = connection.execute("""

            SELECT

                COUNT(*) AS total_predictions,

                COUNT(DISTINCT request_id)
                    AS total_requests,

                COUNT(DISTINCT topic)
                    AS total_topics,

                COUNT(DISTINCT model_key)
                    AS total_models,

                COALESCE(
                    AVG(processing_time), 0
                ) AS average_processing_time

            FROM prediction_history

        """).fetchone()

        topic_rows = connection.execute("""

            SELECT

                topic,

                COUNT(*) AS count

            FROM prediction_history

            GROUP BY topic

            ORDER BY count DESC

        """).fetchall()

        model_rows = connection.execute("""

            SELECT

                model_key,

                model_name,

                COUNT(*) AS count

            FROM prediction_history

            GROUP BY model_key, model_name

            ORDER BY count DESC

        """).fetchall()

        daily_rows = connection.execute("""

            SELECT

                DATE(created_at, 'localtime')
                    AS date,

                COUNT(*) AS count

            FROM prediction_history

            WHERE DATE(created_at, 'localtime')
                >= DATE('now', 'localtime', '-6 days')

            GROUP BY DATE(created_at, 'localtime')

            ORDER BY date ASC

        """).fetchall()

        mode_rows = connection.execute("""

            SELECT

                prediction_mode,

                COUNT(*) AS count

            FROM prediction_history

            GROUP BY prediction_mode

        """).fetchall()

    result = dict(overview)

    result["average_processing_time"] = round(

        result["average_processing_time"],

        4

    )

    result["topic_statistics"] = [

        dict(row) for row in topic_rows

    ]

    result["model_statistics"] = [

        dict(row) for row in model_rows

    ]

    result["daily_statistics"] = [

        dict(row) for row in daily_rows

    ]

    result["mode_statistics"] = [

        dict(row) for row in mode_rows

    ]

    return result
