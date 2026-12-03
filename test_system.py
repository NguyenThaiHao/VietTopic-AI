
from pathlib import Path
from tempfile import TemporaryDirectory
from app import create_app
import math
import time

RESULTS = []
START_TIME = time.perf_counter()


def check(name, condition, detail=""):
    passed = bool(condition)
    RESULTS.append((name, passed))

    status = "PASS" if passed else "FAIL"
    print(f"[{status}] {name}")

    if detail:
        print(f"       {detail}")


def request_api(client, method, url, **kwargs):
    response = client.open(
        url,
        method=method,
        **kwargs
    )

    payload = response.get_json(silent=True) or {}

    return response.status_code, payload


def valid_prediction(status, payload):
    data = payload.get("data", {})

    return (
        status == 200
        and payload.get("success") is True
        and data.get("success") is True
        and len(data.get("top_predictions", [])) == 5
    )


def test_system(client, app):

    print("\n" + "=" * 65)
    print("PHAN 1: KIEM TRA GIAO DIEN")
    print("=" * 65)

    pages = {
        "/": "Trang tong quan",
        "/predict": "Phan loai van ban",
        "/compare": "So sanh mo hinh",
        "/batch": "Phan loai hang loat",
        "/history": "Lich su phan loai",
        "/statistics": "Thong ke",
        "/metrics": "Ket qua thuc nghiem",
        "/about": "Gioi thieu de tai"
    }

    for url, name in pages.items():
        try:
            response = client.get(url)

            check(
                name,
                response.status_code == 200
                and response.mimetype == "text/html",
                f"HTTP {response.status_code}"
            )

        except Exception as error:
            check(name, False, str(error))

    print("\n" + "=" * 65)
    print("PHAN 2: KIEM TRA CSS VA JAVASCRIPT")
    print("=" * 65)

    static_files = [
        "css/style.css",
        "js/main.js",
        "js/dashboard.js",
        "js/predict.js",
        "js/compare.js",
        "js/batch.js",
        "js/history.js",
        "js/statistics.js",
        "js/metrics.js",
        "js/about.js"
    ]

    for filename in static_files:
        response = client.get("/static/" + filename)

        check(
            filename,
            response.status_code == 200
            and len(response.data) > 0
        )

    print("\n" + "=" * 65)
    print("PHAN 3: KIEM TRA API HE THONG")
    print("=" * 65)

    status, payload = request_api(
        client, "GET", "/api/status"
    )

    check(
        "4 mo hinh AI san sang",
        status == 200
        and payload.get("data", {}).get(
            "available_models"
        ) == 4
    )

    status, payload = request_api(
        client, "GET", "/api/models"
    )

    check(
        "Danh sach 4 mo hinh",
        status == 200
        and len(payload.get("data", [])) == 4
    )

    status, payload = request_api(
        client, "GET", "/api/topics"
    )

    check(
        "Danh sach 10 chu de",
        status == 200
        and len(payload.get("data", [])) == 10
    )

    print("\n" + "=" * 65)
    print("PHAN 4: KIEM TRA 4 MO HINH AI")
    print("=" * 65)

    text = (
        "Đội tuyển bóng đá Việt Nam giành chiến thắng "
        "trong trận chung kết giải vô địch."
    )

    models = [
        "naive_bayes",
        "logistic_regression",
        "linear_svm",
        "phobert"
    ]

    history_ids = []

    for model in models:

        status, payload = request_api(
            client,
            "POST",
            "/api/predict",
            json={
                "text": text,
                "model_key": model,
                "top_k": 5,
                "save_history": True
            }
        )

        data = payload.get("data", {})

        check(
            f"Du doan bang {model}",
            valid_prediction(status, payload),
            f"Chu de: {data.get('topic', 'N/A')}"
        )

        if data.get("history_id") is not None:
            history_ids.append(data["history_id"])

        if model == "linear_svm":

            check(
                "SVM hien thi diem quyet dinh",
                data.get("score_type") == "decision_score"
                and data.get("probability_percent") is None
            )

        else:

            probability = data.get("probability_percent")

            check(
                f"Xac suat hop le - {model}",
                isinstance(probability, (int, float))
                and 0 <= probability <= 100
            )

    print("\n" + "=" * 65)
    print("PHAN 5: SO SANH MO HINH")
    print("=" * 65)

    status, payload = request_api(
        client,
        "POST",
        "/api/compare",
        json={
            "text": text,
            "top_k": 5,
            "save_history": True
        }
    )

    data = payload.get("data", {})

    check(
        "So sanh thanh cong 4 mo hinh",
        status == 200
        and data.get("successful_models") == 4
    )

    check(
        "Luu 4 ket qua so sanh",
        data.get("saved_history", {}).get(
            "saved_count"
        ) == 4
    )

    print("\n" + "=" * 65)
    print("PHAN 6: PHAN LOAI HANG LOAT")
    print("=" * 65)

    texts = [
        "Đội tuyển Việt Nam chiến thắng trận bóng đá.",
        "Giá vàng và thị trường chứng khoán tăng mạnh.",
        "Bác sĩ khuyến cáo người dân tiêm vaccine.",
        "Công ty ra mắt bộ vi xử lý máy tính mới.",
        "Tòa án xét xử vụ án lừa đảo tài sản."
    ]

    status, payload = request_api(
        client,
        "POST",
        "/api/batch",
        json={
            "texts": texts,
            "model_key": "linear_svm",
            "top_k": 5,
            "save_history": True
        }
    )

    data = payload.get("data", {})

    check(
        "Phan loai hang loat 5 van ban",
        status == 200
        and data.get("successful_texts") == 5
    )

    check(
        "Luu 5 ket qua hang loat",
        data.get("saved_history", {}).get(
            "saved_count"
        ) == 5
    )

    print("\n" + "=" * 65)
    print("PHAN 7: LICH SU VA SQLITE")
    print("=" * 65)

    status, payload = request_api(
        client, "GET", "/api/history"
    )

    check(
        "Lich su co 13 ket qua",
        status == 200
        and payload.get("data", {}).get("total") == 13
    )

    status, payload = request_api(
        client,
        "GET",
        "/api/history",
        query_string={"page": 1, "page_size": 5}
    )

    check(
        "Phan trang lich su",
        status == 200
        and len(
            payload.get("data", {}).get("items", [])
        ) == 5
    )

    status, payload = request_api(
        client,
        "GET",
        "/api/history",
        query_string={"model_key": "linear_svm"}
    )

    check(
        "Loc theo Linear SVM",
        status == 200
        and payload.get("data", {}).get("total") == 7
    )

    if history_ids:

        prediction_id = history_ids[0]

        status, payload = request_api(
            client,
            "GET",
            f"/api/history/{prediction_id}"
        )

        check(
            "Xem chi tiet lich su",
            status == 200
            and len(
                payload.get("data", {}).get(
                    "top_predictions", []
                )
            ) == 5
        )

    else:
        check("Xem chi tiet lich su", False)

    print("\n" + "=" * 65)
    print("PHAN 8: THONG KE")
    print("=" * 65)

    status, payload = request_api(
        client, "GET", "/api/statistics"
    )

    data = payload.get("data", {})

    check(
        "Thong ke 13 luot phan loai",
        status == 200
        and data.get("total_predictions") == 13
    )

    check(
        "Thong ke 6 yeu cau",
        data.get("total_requests") == 6
    )

    check(
        "Thong ke 4 mo hinh",
        data.get("total_models") == 4
    )

    check(
        "Tong phan bo chu de",
        sum(
            item["count"]
            for item in data.get("topic_statistics", [])
        ) == 13
    )

    check(
        "Tong phan bo mo hinh",
        sum(
            item["count"]
            for item in data.get("model_statistics", [])
        ) == 13
    )

    check(
        "Tong phan bo hinh thuc",
        sum(
            item["count"]
            for item in data.get("mode_statistics", [])
        ) == 13
    )

    print("\n" + "=" * 65)
    print("PHAN 9: KET QUA THUC NGHIEM")
    print("=" * 65)

    status, payload = request_api(
        client, "GET", "/api/metrics"
    )

    rows = payload.get("data", {}).get("metrics", [])

    check(
        "Ket qua thuc nghiem 4 mo hinh",
        status == 200 and len(rows) == 4
    )

    check(
        "Tap Test co 46788 van ban",
        len(rows) == 4
        and all(row["Samples"] == 46788 for row in rows)
    )

    check(
        "So du doan dung va sai nhat quan",
        len(rows) == 4
        and all(
            row["Correct_Predictions"]
            + row["Incorrect_Predictions"]
            == row["Samples"]
            for row in rows
        )
    )

    check(
        "Accuracy khop so du doan dung",
        len(rows) == 4
        and all(
            math.isclose(
                row["Accuracy"],
                row["Correct_Predictions"] / row["Samples"],
                abs_tol=1e-8
            )
            for row in rows
        )
    )

    if rows:
        best = max(rows, key=lambda row: row["F1_Macro"])

        check(
            "Logistic Regression dung dau F1 Macro",
            best["Model"] == "Logistic Regression"
        )

    print("\n" + "=" * 65)
    print("PHAN 10: KIEM TRA DAU VAO KHONG HOP LE")
    print("=" * 65)

    invalid_cases = [
        ("Van ban rong", {"text": ""}),
        ("Chi co khoang trang", {"text": "   "}),
        ("Van ban null", {"text": None}),
        ("Sai kieu du lieu", {"text": 123}),
        (
            "Mo hinh khong ton tai",
            {"text": text, "model_key": "unknown"}
        ),
        (
            "Top K khong hop le",
            {"text": text, "top_k": 20}
        ),
        (
            "Van ban qua dai",
            {"text": "a" * 20001}
        )
    ]

    for name, body in invalid_cases:

        status, payload = request_api(
            client,
            "POST",
            "/api/predict",
            json=body
        )

        check(name, status == 400)

    print("\n" + "=" * 65)
    print("PHAN 11: KIEM TRA LUU VA XOA DU LIEU")
    print("=" * 65)

    status, payload = request_api(
        client,
        "POST",
        "/api/predict",
        json={
            "text": text,
            "model_key": "linear_svm",
            "save_history": False
        }
    )

    predict_ok = status == 200

    status, payload = request_api(
        client, "GET", "/api/history"
    )

    check(
        "Du doan khong luu lich su",
        predict_ok
        and payload.get("data", {}).get("total") == 13
    )

    if history_ids:

        prediction_id = history_ids[0]

        status, payload = request_api(
            client,
            "DELETE",
            f"/api/history/{prediction_id}"
        )

        deleted = status == 200

        status, payload = request_api(
            client,
            "GET",
            f"/api/history/{prediction_id}"
        )

        check(
            "Xoa mot ket qua",
            deleted and status == 404
        )

    else:
        check("Xoa mot ket qua", False)

    status, payload = request_api(
        client,
        "DELETE",
        "/api/history",
        json={"confirm": False}
    )

    check(
        "Chan xoa toan bo khi chua xac nhan",
        status == 400
    )

    status, payload = request_api(
        client,
        "DELETE",
        "/api/history",
        json={"confirm": True}
    )

    check(
        "Xoa 12 ket qua con lai",
        status == 200
        and payload.get("data", {}).get(
            "deleted_count"
        ) == 12
    )

    status, payload = request_api(
        client, "GET", "/api/history"
    )

    check(
        "Lich su rong sau khi xoa",
        status == 200
        and payload.get("data", {}).get("total") == 0
    )


def print_summary():

    total = len(RESULTS)
    passed = sum(result[1] for result in RESULTS)
    failed = total - passed

    elapsed = time.perf_counter() - START_TIME

    print("\n" + "=" * 65)
    print("TONG KET KIEM THU VIETTOPIC AI")
    print("=" * 65)

    print(f"Tong so bai kiem thu : {total}")
    print(f"Thanh cong           : {passed}")
    print(f"That bai             : {failed}")
    print(f"Thoi gian            : {elapsed:.2f} giay")

    if failed:
        print("\nCAC BAI KIEM THU THAT BAI:")

        for name, success in RESULTS:
            if not success:
                print(f" - {name}")

    else:
        print("\nTOAN BO BAI KIEM THU DA THANH CONG!")

    print("=" * 65)

    return failed == 0


if __name__ == "__main__":

    with TemporaryDirectory() as temp_dir:

        db_path = Path(temp_dir) / "test_system.db"

        app = create_app({
            "TESTING": True,
            "DATABASE_PATH": db_path
        })

        assert Path(
            app.config["DATABASE_PATH"]
        ).resolve() == db_path.resolve()

        with app.test_client() as client:
            test_system(client, app)

        success = print_summary()

    print("\nDatabase tam da duoc don dep.")
    print("Khong su dung database lich su chinh.")

    raise SystemExit(0 if success else 1)

# END TEST SYSTEM
