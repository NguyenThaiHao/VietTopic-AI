
"use strict";

// VIETTOPIC AI - STATISTICS

const statisticsCharts = {};

const statisticsColors = [
    "#2563eb", "#16a34a", "#ea580c",
    "#7c3aed", "#0891b2", "#db2777",
    "#ca8a04", "#64748b", "#dc2626",
    "#4f46e5"
];

const statisticsTopics = [
    "Chính trị - Xã hội",
    "Đời sống",
    "Khoa học",
    "Kinh doanh",
    "Pháp luật",
    "Sức khỏe",
    "Thế giới",
    "Thể thao",
    "Văn hóa",
    "Vi tính"
];

const statisticsModels = {
    naive_bayes: "Multinomial Naive Bayes",
    logistic_regression: "Logistic Regression",
    linear_svm: "Linear SVM",
    phobert: "PhoBERT"
};

const statisticsModes = {
    single: "Phân loại đơn",
    compare: "So sánh mô hình",
    batch: "Phân loại hàng loạt"
};


// 1. CẬP NHẬT THÔNG TIN

function setStatisticsText(id, value) {
    document.getElementById(id).textContent = value;
}


// 2. VẼ BIỂU ĐỒ

function drawStatisticsChart(
    id, type, labels, values, horizontal = false
) {
    const canvas = document.getElementById(id);

    if (statisticsCharts[id]) {
        statisticsCharts[id].destroy();
        delete statisticsCharts[id];
    }

    const noteId = id.replace("-chart", "-note");

    const note = document.getElementById(noteId);

    note.textContent = labels.map(
        (label, index) => `${label}: ${values[index]}`
    ).join(" | ");

    const total = values.reduce(
        (sum, value) => sum + value, 0
    );

    if (total === 0) {
        canvas.hidden = true;
        note.textContent = "Chưa có dữ liệu thống kê.";
        return;
    }

    if (typeof Chart === "undefined") {
        canvas.hidden = true;
        note.textContent +=
            " — Không tải được thư viện Chart.js.";
        return;
    }

    canvas.hidden = false;

    const isLine = type === "line";
    const isDoughnut = type === "doughnut";

    const options = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                display: isDoughnut,
                position: "bottom"
            }
        }
    };

    if (!isDoughnut) {
        options.indexAxis = horizontal ? "y" : "x";

        options.scales = horizontal
            ? {
                x: {
                    beginAtZero: true,
                    ticks: { precision: 0 }
                }
            }
            : {
                y: {
                    beginAtZero: true,
                    ticks: { precision: 0 }
                }
            };
    }

    statisticsCharts[id] = new Chart(canvas, {
        type: type,
        data: {
            labels: labels,
            datasets: [{
                label: "Số lượt phân loại",
                data: values,
                backgroundColor: isLine
                    ? "rgba(37, 99, 235, 0.12)"
                    : statisticsColors,
                borderColor: isLine
                    ? "#2563eb"
                    : "#ffffff",
                borderWidth: isLine ? 3 : 1,
                borderRadius: 6,
                tension: 0.3,
                fill: isLine
            }]
        },
        options: options
    });
}


// 3. CHUẨN HÓA THỐNG KÊ CHỦ ĐỀ

function getTopicStatistics(data) {
    const counts = new Map(
        (data.topic_statistics || []).map(
            item => [item.topic, Number(item.count) || 0]
        )
    );

    return statisticsTopics.map(topic => ({
        topic: topic,
        count: counts.get(topic) || 0
    }));
}


// 4. HIỂN THỊ BẢNG CHI TIẾT

function renderTopicStatistics(items, total) {
    const body = document.getElementById(
        "topic-statistics-body"
    );

    body.innerHTML = items.map((item, index) => {
        const percent = total > 0
            ? item.count / total * 100
            : 0;

        return `
            <tr>
                <td>${index + 1}</td>
                <td>${escapeHtml(item.topic)}</td>
                <td>${formatNumber(item.count)}</td>
                <td>
                    <strong>${percent.toFixed(2)}%</strong>
                    <div class="statistics-progress">
                        <div
                            class="statistics-progress-fill"
                            style="width:${percent}%">
                        </div>
                    </div>
                </td>
            </tr>
        `;
    }).join("");
}


// 5. HIỂN THỊ TOÀN BỘ THỐNG KÊ

function renderStatistics(data) {

    const total = Number(data.total_predictions) || 0;

    setStatisticsText(
        "stat-predictions",
        formatNumber(total)
    );

    setStatisticsText(
        "stat-requests",
        formatNumber(data.total_requests || 0)
    );

    setStatisticsText(
        "stat-models",
        `${data.total_models || 0}/4`
    );

    setStatisticsText(
        "stat-time",
        total > 0
            ? formatDuration(data.average_processing_time)
            : "—"
    );

    setStatisticsText(
        "stat-summary",
        `Hệ thống đã lưu ${formatNumber(total)} lượt ` +
        `phân loại từ ${data.total_requests || 0} yêu cầu. ` +
        `Có ${data.total_topics || 0}/10 chủ đề ` +
        `đã xuất hiện trong lịch sử.`
    );

    setStatisticsText(
        "stat-update",
        "Cập nhật lúc: " +
        new Date().toLocaleString("vi-VN")
    );

    // Biểu đồ chủ đề

    const topics = getTopicStatistics(data);

    drawStatisticsChart(
        "topic-chart",
        "bar",
        topics.map(item => item.topic),
        topics.map(item => item.count),
        true
    );

    renderTopicStatistics(topics, total);

    // Biểu đồ mô hình

    const modelCounts = new Map(
        (data.model_statistics || []).map(
            item => [
                item.model_key,
                Number(item.count) || 0
            ]
        )
    );

    const modelKeys = Object.keys(statisticsModels);

    drawStatisticsChart(
        "model-chart",
        "doughnut",
        modelKeys.map(key => statisticsModels[key]),
        modelKeys.map(key => modelCounts.get(key) || 0)
    );

    // Biểu đồ 7 ngày

    const dailyCounts = new Map(
        (data.daily_statistics || []).map(
            item => [
                item.date,
                Number(item.count) || 0
            ]
        )
    );

    const dailyLabels = [];
    const dailyValues = [];

    const formatter = new Intl.DateTimeFormat("en-CA", {
        timeZone: "Asia/Ho_Chi_Minh",
        year: "numeric",
        month: "2-digit",
        day: "2-digit"
    });

    for (let i = 6; i >= 0; i--) {
        const date = new Date(
            Date.now() - i * 86400000
        );

        const parts = Object.fromEntries(
            formatter.formatToParts(date).map(
                part => [part.type, part.value]
            )
        );

        const key =
            `${parts.year}-${parts.month}-${parts.day}`;

        dailyLabels.push(
            `${parts.day}/${parts.month}`
        );

        dailyValues.push(
            dailyCounts.get(key) || 0
        );
    }

    drawStatisticsChart(
        "daily-chart",
        "line",
        dailyLabels,
        dailyValues
    );

    // Biểu đồ hình thức phân loại

    const modeCounts = new Map(
        (data.mode_statistics || []).map(
            item => [
                item.prediction_mode,
                Number(item.count) || 0
            ]
        )
    );

    const modeKeys = Object.keys(statisticsModes);

    drawStatisticsChart(
        "mode-chart",
        "doughnut",
        modeKeys.map(key => statisticsModes[key]),
        modeKeys.map(key => modeCounts.get(key) || 0)
    );
}


// 6. TẢI DỮ LIỆU TỪ BACKEND

async function loadStatistics() {

    const button = document.getElementById(
        "stat-refresh"
    );

    if (button.disabled) return;

    setButtonLoading(button, true);

    try {
        const data = await apiRequest(
            "/api/statistics"
        );

        renderStatistics(data);

    } catch (error) {

        setStatisticsText(
            "stat-update",
            "Không thể tải dữ liệu thống kê."
        );

        showToast(
            error.message || "Lỗi tải thống kê.",
            "error"
        );

    } finally {
        setButtonLoading(button, false);
    }
}


// 7. KHỞI TẠO TRANG

document.addEventListener("DOMContentLoaded", () => {

    document.getElementById("stat-refresh")
        .addEventListener("click", loadStatistics);

    loadStatistics();

});
