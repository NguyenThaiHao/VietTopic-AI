
// ==========================================================
// VIETTOPIC AI - DASHBOARD
// ==========================================================

"use strict";

let topicChart = null;
let modelChart = null;

const chartColors = [
    "#2563eb",
    "#16a34a",
    "#7c3aed",
    "#ea580c",
    "#0891b2",
    "#db2777",
    "#ca8a04",
    "#4f46e5",
    "#64748b",
    "#dc2626"
];


// 1. TẢI TRẠNG THÁI HỆ THỐNG

async function loadDashboardStatus() {

    const data = await apiRequest("/api/status");

    document.getElementById("total-models").textContent =
        formatNumber(data.available_models);

    document.getElementById("total-topics").textContent =
        formatNumber(data.total_topics);

    const container = document.getElementById(
        "dashboard-models"
    );

    container.innerHTML = "";

    const models = await apiRequest("/api/models");

    const statusModels = Array.isArray(data.models)
        ? data.models
        : [];

    models.forEach(model => {

        const status = statusModels.find(
            item => item.model_key === model.model_key
        );

        const available = status?.available === true;

        const statusText = status?.available === true
            ? "Sẵn có"
            : status?.available === false
                ? "Thiếu tệp"
                : "Chưa xác định";

        const isPhoBERT = model.model_key === "phobert";

        const item = document.createElement("div");

        item.className = "model-item";

        item.innerHTML = `
            <div class="model-item-icon
                ${isPhoBERT ? "icon-purple" : "icon-blue"}">

                <i class="bi
                    ${isPhoBERT ? "bi-cpu-fill" : "bi-diagram-3"}">
                </i>

            </div>

            <div class="model-item-info">

                <h3>${escapeHtml(model.name)}</h3>

                <p>${escapeHtml(model.type)}</p>

                <p>${escapeHtml(model.description)}</p>

            </div>

            <span class="model-status
                ${available ? "" : "unavailable"}">

                ${statusText}

            </span>
        `;

        container.appendChild(item);

    });

}


// 2. TẢI THỐNG KÊ SQLITE

async function loadDashboardStatistics() {

    const data = await apiRequest("/api/statistics");

    document.getElementById(
        "total-predictions"
    ).textContent = formatNumber(data.total_predictions);

    document.getElementById(
        "average-time"
    ).textContent = data.total_predictions > 0
        ? formatDuration(data.average_processing_time)
        : "—";

    renderTopicChart(data.topic_statistics || []);

    renderModelChart(data.model_statistics || []);

}


// 3. BIỂU ĐỒ CHỦ ĐỀ

function renderTopicChart(items) {

    const empty = document.getElementById("topic-empty");

    const box = document.getElementById("topic-chart-box");

    if (topicChart) {
        topicChart.destroy();
        topicChart = null;
    }

    if (!items.length || typeof Chart === "undefined") {

        empty.classList.remove("hidden");
        box.classList.add("hidden");

        if (items.length) {
            empty.textContent = "Không tải được thư viện biểu đồ.";
        }

        return;
    }

    empty.classList.add("hidden");
    box.classList.remove("hidden");

    topicChart = new Chart(
        document.getElementById("topic-chart"),
        {
            type: "doughnut",

            data: {
                labels: items.map(item => item.topic),

                datasets: [{
                    data: items.map(item => item.count),
                    backgroundColor: chartColors,
                    borderWidth: 2,
                    borderColor: "#ffffff"
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: "62%",

                plugins: {
                    legend: {
                        position: "bottom",

                        labels: {
                            padding: 15,
                            usePointStyle: true
                        }
                    }
                }
            }
        }
    );

}


// 4. BIỂU ĐỒ MÔ HÌNH

function renderModelChart(items) {

    const empty = document.getElementById("model-empty");

    const box = document.getElementById("model-chart-box");

    if (modelChart) {
        modelChart.destroy();
        modelChart = null;
    }

    if (!items.length || typeof Chart === "undefined") {

        empty.classList.remove("hidden");
        box.classList.add("hidden");

        if (items.length) {
            empty.textContent = "Không tải được thư viện biểu đồ.";
        }

        return;
    }

    empty.classList.add("hidden");
    box.classList.remove("hidden");

    modelChart = new Chart(
        document.getElementById("model-chart"),
        {
            type: "bar",

            data: {
                labels: items.map(item => item.model_name),

                datasets: [{
                    label: "Lượt phân loại",
                    data: items.map(item => item.count),
                    backgroundColor: chartColors,
                    borderRadius: 6
                }]
            },

            options: {
                indexAxis: "y",
                responsive: true,
                maintainAspectRatio: false,

                plugins: {
                    legend: {
                        display: false
                    }
                },

                scales: {
                    x: {
                        beginAtZero: true,
                        ticks: {
                            precision: 0
                        }
                    }
                }
            }
        }
    );

}


// 5. LỊCH SỬ GẦN ĐÂY

async function loadRecentHistory() {

    const data = await apiRequest(
        "/api/history?page=1&page_size=5"
    );

    const tbody = document.getElementById(
        "recent-history"
    );

    const items = data.items || [];

    if (!items.length) {

        tbody.innerHTML = `
            <tr>
                <td colspan="6">
                    <div class="empty-state">
                        <i class="bi bi-clock-history"></i>
                        <h3>Chưa có lịch sử phân loại</h3>
                        <p>Kết quả đã lưu sẽ xuất hiện tại đây.</p>
                    </div>
                </td>
            </tr>
        `;

        return;
    }

    tbody.innerHTML = items.map((item, index) => {

        const text = String(item.original_text || "");

        const preview = text.length > 75
            ? text.slice(0, 75) + "..."
            : text;

        return `
            <tr>

                <td>${index + 1}</td>

                <td>${escapeHtml(preview)}</td>

                <td>${escapeHtml(item.model_name)}</td>

                <td>
                    <span class="badge badge-blue">
                        ${escapeHtml(item.topic)}
                    </span>
                </td>

                <td>${escapeHtml(formatPredictionScore(item))}</td>

                <td>${escapeHtml(formatDateTime(item.created_at))}</td>

            </tr>
        `;

    }).join("");

}


// 6. HIỂN THỊ KẾT QUẢ DỰ ĐOÁN

function renderQuickResult(data) {

    document.getElementById("result-topic").textContent =
        data.topic;

    document.getElementById("result-model").textContent =
        data.model_name;

    document.getElementById("result-score-label").textContent =
        data.score_type === "probability"
            ? "Xác suất dự đoán"
            : "Điểm quyết định SVM";

    document.getElementById("result-score").textContent =
        formatPredictionScore(data);

    document.getElementById("result-time").textContent =
        formatDuration(data.processing_time);

    document.getElementById("result-words").textContent =
        formatNumber(data.word_count);

    const container = document.getElementById(
        "quick-top-results"
    );

    container.innerHTML = "";

    (data.top_predictions || []).forEach((item, index) => {

        const row = document.createElement("div");

        row.className = "model-item";

        row.style.background = "#ffffff";

        row.innerHTML = `
            <span class="badge badge-blue">
                ${index + 1}
            </span>

            <div class="model-item-info">
                <h3>${escapeHtml(item.topic)}</h3>
            </div>

            <strong>
                ${escapeHtml(formatPredictionScore(item))}
            </strong>
        `;

        container.appendChild(row);

    });

    document.getElementById("quick-result")
        .classList.remove("hidden");

}


// 7. FORM PHÂN LOẠI NHANH

function initQuickPrediction() {

    const form = document.getElementById(
        "quick-predict-form"
    );

    const textarea = document.getElementById(
        "quick-text"
    );

    const button = document.getElementById(
        "quick-submit"
    );

    const exampleButton = document.getElementById(
        "quick-example"
    );

    const clearButton = document.getElementById(
        "quick-clear"
    );

    const modelSelect = document.getElementById(
        "quick-model"
    );

    const saveCheckbox = document.getElementById(
        "quick-save"
    );

    function updateCount() {

        document.getElementById(
            "character-count"
        ).textContent = formatNumber(textarea.value.length);

    }

    textarea.addEventListener("input", updateCount);

    exampleButton.addEventListener("click", () => {

        textarea.value =
            "Đội tuyển bóng đá Việt Nam đã giành " +
            "chiến thắng trong trận chung kết sau " +
            "một màn trình diễn ấn tượng.";

        updateCount();

    });

    clearButton.addEventListener("click", () => {

        textarea.value = "";

        updateCount();

        document.getElementById("quick-result")
            .classList.add("hidden");

        textarea.focus();

    });

    form.addEventListener("submit", async event => {

        event.preventDefault();

        const text = textarea.value.trim();

        if (!text) {

            showToast(
                "Vui lòng nhập nội dung cần phân loại.",
                "warning"
            );

            return;
        }

        setButtonLoading(button, true);

        const controls = [
            textarea,
            modelSelect,
            saveCheckbox,
            exampleButton,
            clearButton
        ];

        controls.forEach(control => {
            control.disabled = true;
        });

        document.getElementById("quick-result")
            .classList.add("hidden");

        try {

            const result = await apiRequest(
                "/api/predict",
                {
                    method: "POST",

                    body: JSON.stringify({

                        text: text,

                        model_key: "logistic_regression",

                        top_k: 5,

                        save_history: saveCheckbox.checked

                    })
                }
            );

            if (!result.success) {
                throw new Error("Phân loại không thành công.");
            }

            renderQuickResult(result);

            showToast("Phân loại văn bản thành công!");

            const refresh = await Promise.allSettled([
                loadDashboardStatistics(),
                loadRecentHistory()
            ]);

            if (refresh.some(item => item.status === "rejected")) {
                showToast(
                    "Đã phân loại nhưng chưa cập nhật được thống kê.",
                    "warning"
                );
            }

        } catch (error) {

            showToast(error.message, "error");

        } finally {

            setButtonLoading(button, false);

            controls.forEach(control => {
                control.disabled = false;
            });

        }

    });

}


// 8. KHỞI TẠO DASHBOARD

document.addEventListener("DOMContentLoaded", async () => {

    initQuickPrediction();

    const results = await Promise.allSettled([
        loadDashboardStatus(),
        loadDashboardStatistics(),
        loadRecentHistory()
    ]);

    results.forEach(result => {

        if (result.status === "rejected") {

            console.error(result.reason);

            showToast(
                result.reason?.message || "Không thể tải dữ liệu.",
                "error"
            );

        }

    });

});
