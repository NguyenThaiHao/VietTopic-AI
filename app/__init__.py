
# ==========================================================
# KHỞI TẠO ỨNG DỤNG FLASK
# ==========================================================

from flask import Flask, jsonify
from app.database.db import init_database


def create_app(test_config=None):

    app = Flask(__name__)

    app.config.update(
        JSON_SORT_KEYS=False,
        MAX_CONTENT_LENGTH=5 * 1024 * 1024,
        DATABASE_PATH=None
    )

    app.json.ensure_ascii = False

    if test_config:
        app.config.update(test_config)

    # Khởi tạo cơ sở dữ liệu SQLite
    init_database(app.config["DATABASE_PATH"])

    # Đăng ký các Blueprint
    from app.routes.api import api_bp
    from app.routes.views import views_bp

    app.register_blueprint(
        api_bp,
        url_prefix="/api"
    )

    app.register_blueprint(views_bp)

    # Xử lý lỗi 400
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            "success": False,
            "error": "Yêu cầu không hợp lệ."
        }), 400

    # Xử lý lỗi 404
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "success": False,
            "error": "Không tìm thấy tài nguyên."
        }), 404

    # Xử lý lỗi 413
    @app.errorhandler(413)
    def too_large(error):
        return jsonify({
            "success": False,
            "error": "Dữ liệu gửi lên quá lớn."
        }), 413

    # Xử lý lỗi 500
    @app.errorhandler(500)
    def server_error(error):
        return jsonify({
            "success": False,
            "error": "Lỗi xử lý phía máy chủ."
        }), 500

    return app
