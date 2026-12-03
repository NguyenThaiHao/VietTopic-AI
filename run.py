from app import create_app

app = create_app()

if __name__ == "__main__":

    print("=" * 65)
    print("HỆ THỐNG PHÂN LOẠI CHỦ ĐỀ TIẾNG VIỆT")
    print("Ứng dụng PhoBERT và học máy")
    print("=" * 65)

    print("Backend: Flask")
    print("Database: SQLite")
    print("Website: http://127.0.0.1:5000")

    print("=" * 65)

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False
    )