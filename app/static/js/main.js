
// ==========================================================
// VIETTOPIC AI - GLOBAL JAVASCRIPT
// ==========================================================

"use strict";


// 1. GỌI REST API

async function apiRequest(url, options = {}) {

    const response = await fetch(url, {

        ...options,

        headers: {
            "Content-Type": "application/json",
            ...(options.headers || {})
        }

    });

    let result;

    try {
        result = await response.json();
    } catch {
        throw new Error(
            "Máy chủ trả về dữ liệu không hợp lệ."
        );
    }

    if (!response.ok || !result.success) {

        throw new Error(
            result.error || "Không thể xử lý yêu cầu."
        );

    }

    return result.data;
}


// 2. HIỂN THỊ THÔNG BÁO

function showToast(message, type = "success") {

    const container = document.getElementById(
        "toast-container"
    );

    if (!container) return;

    const toast = document.createElement("div");

    toast.className = `toast ${type}`;

    const icon = document.createElement("i");

    const icons = {
        success: "bi bi-check-circle-fill",
        error: "bi bi-x-circle-fill",
        warning: "bi bi-exclamation-triangle-fill",
        info: "bi bi-info-circle-fill"
    };

    icon.className = icons[type] || icons.info;

    const content = document.createElement("span");

    content.textContent = message;

    toast.append(icon, content);

    container.appendChild(toast);

    setTimeout(() => {
        toast.remove();
    }, 4000);
}


// 3. KIỂM TRA TRẠNG THÁI HỆ THỐNG

async function checkSystemStatus() {

    const sidebarStatus = document.getElementById(
        "sidebar-status"
    );

    const headerStatus = document.getElementById(
        "header-status"
    );

    const dots = [
        document.getElementById("sidebar-status-dot"),
        document.getElementById("header-status-dot")
    ].filter(Boolean);

    try {

        const status = await apiRequest("/api/status");

        const available = status.available_models;

        const total = status.total_models;

        const ready = available === total && total > 0;

        if (sidebarStatus) {
            sidebarStatus.textContent =
                `${available}/${total} tệp mô hình sẵn có`;
        }

        if (headerStatus) {
            headerStatus.textContent = ready
                ? "Hệ thống sẵn sàng"
                : "Thiếu tệp mô hình";
        }

        dots.forEach(dot => {

            dot.classList.remove("online", "offline");

            dot.classList.add(
                ready ? "online" : "offline"
            );

        });

        return status;

    } catch (error) {

        if (sidebarStatus) {
            sidebarStatus.textContent =
                "Không thể kết nối";
        }

        if (headerStatus) {
            headerStatus.textContent =
                "Mất kết nối";
        }

        dots.forEach(dot => {

            dot.classList.remove("online");

            dot.classList.add("offline");

        });

        return null;
    }
}


// 4. MENU RESPONSIVE

function initSidebar() {

    const sidebar = document.getElementById("sidebar");

    const overlay = document.getElementById(
        "sidebar-overlay"
    );

    const toggle = document.getElementById(
        "menu-toggle"
    );

    if (!sidebar || !overlay || !toggle) return;

    function closeSidebar() {

        sidebar.classList.remove("open");

        overlay.classList.remove("show");

    }

    toggle.addEventListener("click", () => {

        sidebar.classList.toggle("open");

        overlay.classList.toggle("show");

    });

    overlay.addEventListener("click", closeSidebar);

    document.addEventListener("keydown", event => {

        if (event.key === "Escape") {
            closeSidebar();
        }

    });

}


// 5. ĐỊNH DẠNG SỐ

function formatNumber(value) {

    const number = Number(value);

    if (value == null || !Number.isFinite(number)) {
        return "—";
    }

    return new Intl.NumberFormat("vi-VN").format(
        number
    );
}


// 6. ĐỊNH DẠNG THỜI GIAN

function formatDuration(seconds) {

    if (seconds == null) return "—";

    const value = Number(seconds);

    if (!Number.isFinite(value)) return "—";

    if (value < 1) {
        return `${Math.round(value * 1000)} ms`;
    }

    return `${value.toFixed(2)} giây`;

}


// 7. ĐỊNH DẠNG NGÀY GIỜ SQLITE

function formatDateTime(value) {

    if (!value) return "—";

    let normalized = String(value).replace(" ", "T");

    if (!/(Z|[+-]\d{2}:\d{2})$/.test(normalized)) {
        normalized += "Z";
    }

    const date = new Date(normalized);

    if (Number.isNaN(date.getTime())) {
        return value;
    }

    return new Intl.DateTimeFormat("vi-VN", {

        dateStyle: "short",

        timeStyle: "medium"

    }).format(date);

}


// 8. HIỂN THỊ ĐIỂM DỰ ĐOÁN

function formatPredictionScore(result) {

    if (
        result.score_type === "probability" &&
        result.probability_percent != null
    ) {

        return `${Number(
            result.probability_percent
        ).toFixed(2)}%`;

    }

    if (
        result.score_type === "decision_score" &&
        result.score != null
    ) {

        return Number(result.score).toFixed(4);

    }

    return "—";
}


// 9. XỬ LÝ TRẠNG THÁI LOADING

function setButtonLoading(button, loading) {

    if (!button) return;

    if (loading) {

        if (button.disabled) return;

        button.dataset.originalHtml = button.innerHTML;

        button.disabled = true;

        button.innerHTML = `
            <span class="spinner"></span>
            Đang xử lý...
        `;

    } else {

        button.disabled = false;

        if (button.dataset.originalHtml) {

            button.innerHTML =
                button.dataset.originalHtml;

            delete button.dataset.originalHtml;
        }
    }
}


// 10. BẢO VỆ NỘI DUNG HIỂN THỊ

function escapeHtml(value) {

    const div = document.createElement("div");

    div.textContent = String(value ?? "");

    return div.innerHTML;

}


// 11. KHỞI TẠO WEBSITE

document.addEventListener("DOMContentLoaded", () => {

    initSidebar();

    checkSystemStatus();

});
