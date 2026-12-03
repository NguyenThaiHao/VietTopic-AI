
# ==========================================================
# VIETTOPIC AI - WEBSITE ROUTES
# ==========================================================

from flask import Blueprint, render_template

views_bp = Blueprint("views", __name__)


# 1. Trang tổng quan
@views_bp.route("/")
def dashboard():
    return render_template("dashboard.html")


# 2. Trang phân loại văn bản
@views_bp.route("/predict")
def predict_page():
    return render_template("predict.html")


# 3. Trang so sánh mô hình
@views_bp.route("/compare")
def compare_page():
    return render_template("compare.html")


# 4. Trang phân loại hàng loạt
@views_bp.route("/batch")
def batch_page():
    return render_template("batch.html")


# 5. Trang lịch sử
@views_bp.route("/history")
def history_page():
    return render_template("history.html")


# 6. Trang thống kê
@views_bp.route("/statistics")
def statistics_page():
    return render_template("statistics.html")


# 7. Trang kết quả thực nghiệm
@views_bp.route("/metrics")
def metrics_page():
    return render_template("metrics.html")


# 8. Trang giới thiệu
@views_bp.route("/about")
def about_page():
    return render_template("about.html")
