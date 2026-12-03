
// ==========================================================
// VIETTOPIC AI - COMPARE MODELS
// ==========================================================

"use strict";

let currentComparison = null;
let compareTimeChart = null;
let compareVoteChart = null;
let compareExampleIndex = 0;

const compareColors = [
    "#2563eb",
    "#16a34a",
    "#ea580c",
    "#7c3aed",
    "#0891b2",
    "#db2777",
    "#ca8a04",
    "#64748b",
    "#dc2626",
    "#4f46e5"
];

const compareExamples = [
    "Đội tuyển bóng đá Việt Nam giành chiến thắng " +
    "trong trận chung kết sau màn trình diễn ấn tượng.",

    "Bác sĩ khuyến cáo người dân nên khám sức khỏe " +
    "định kỳ và duy trì chế độ dinh dưỡng hợp lý.",

    "Doanh nghiệp công bố báo cáo tài chính với " +
    "doanh thu và lợi nhuận tăng trưởng mạnh.",

    "Công ty công nghệ ra mắt bộ vi xử lý mới " +
    "với hiệu năng cao và khả năng tiết kiệm điện.",

    "Liên hoan phim giới thiệu nhiều tác phẩm " +
    "điện ảnh và tôn vinh các nghệ sĩ."
];


// 1. CẬP NHẬT SỐ KÝ TỰ

function updateCompareCount() {

    const text = document.getElementById(
        "compare-text"
    ).value;

    document.getElementById(
        "compare-count"
    ).textContent = formatNumber(text.length);

}


// 2. XÓA KẾT QUẢ CŨ

function resetComparison() {

    currentComparison = null;

    document.getElementById("compare-empty")
        .classList.remove("hidden");

    document.getElementById("compare-result")
        .classList.add("hidden");

    if (compareTimeChart) {
        compareTimeChart.destroy();
        compareTimeChart = null;
    }

    if (compareVoteChart) {
        compareVoteChart.destroy();
        compareVoteChart = null;
    }

}


// 3. HIỂN THỊ THỐNG KÊ TỔNG HỢP

function renderComparisonSummary(data) {

    document.getElementById(
        "compare-success"
    ).textContent =
        `${data.successful_models}/${data.total_models}`;

    document.getElementById(
        "consensus-topic"
    ).textContent =
        data.consensus_topic || "Không có duy nhất";

    const percentage = Number(data.consensus_percent);

    document.getElementById(
        "consensus-percent"
    ).textContent =
        data.consensus_percent != null &&
        Number.isFinite(percentage)
            ? `${percentage.toFixed(1)}%`
            : "—";

    document.getElementById(
        "compare-total-time"
    ).textContent =
        formatDuration(data.processing_time);

    let description;

    if (data.consensus_topic) {

        description =
            `${data.consensus_count}/${data.successful_models} ` +
            `mô hình xử lý thành công dự đoán chủ đề ` +
            `"${data.consensus_topic}". ` +
            "Đây là mức đồng thuận giữa các mô hình, " +
            "không phải độ chính xác.";

    } else {

        const tiedTopics = Array.isArray(data.tied_topics)
            ? data.tied_topics
            : [];

        description =
            "Không có một chủ đề dẫn đầu duy nhất. " +
            (
                tiedTopics.length
                    ? "Các chủ đề đồng hạng: " +
                      tiedTopics.join(", ") + "."
                    : ""
            );

    }

    document.getElementById(
        "consensus-description"
    ).textContent = description;

    const savedCount = data.saved_history?.saved_count;

    document.getElementById(
        "compare-history-notice"
    ).textContent = savedCount != null

        ? `Đã lưu ${savedCount} kết quả vào lịch sử.`

        : "Kết quả so sánh không được lưu vào lịch sử.";

}


// 4. HIỂN THỊ LỖI TỪNG MÔ HÌNH

function renderComparisonErrors(errors) {

    const container = document.getElementById(
        "compare-errors"
    );

    container.innerHTML = "";

    if (!errors.length) {

        container.classList.add("hidden");

        return;
    }

    container.classList.remove("hidden");

    errors.forEach(error => {

        const item = document.createElement("div");

        item.className = "compare-error-item";

        item.textContent =
            `${error.model_name || error.model_key}: ` +
            `${error.error || "Không thể phân loại."}`;

        container.appendChild(item);

    });

}


// 5. HIỂN THỊ KẾT QUẢ TỪNG MÔ HÌNH

function renderComparisonModels(results) {

    const container = document.getElementById(
        "compare-model-results"
    );

    container.innerHTML = "";

    results.forEach(result => {

        const isPhoBERT = result.model_key === "phobert";

        const scoreLabel =
            result.score_type === "probability"
                ? "Xác suất dự đoán"
                : "Điểm quyết định SVM";

        const card = document.createElement("article");

        card.className = "card compare-model-card";

        const topResults = result.top_predictions || [];

        const topHtml = topResults.map((item, index) => `
            <div class="compare-top-item">

                <div class="compare-top-name">

                    <span class="prediction-rank-number">
                        ${index + 1}
                    </span>

                    <strong>
                        ${escapeHtml(item.topic)}
                    </strong>

                </div>

                <strong>
                    ${escapeHtml(formatPredictionScore(item))}
                </strong>

            </div>
        `).join("");

        card.innerHTML = `

            <div class="card-header">

                <div class="compare-model-header">

                    <div class="model-item-icon
                        ${isPhoBERT ? "icon-purple" : "icon-blue"}">

                        <i class="bi bi-cpu"></i>

                    </div>

                    <div>

                        <h2>
                            ${escapeHtml(result.model_name)}
                        </h2>

                        <p>
                            ${escapeHtml(
                                result.model_type ||
                                (isPhoBERT
                                    ? "Deep Learning"
                                    : "Machine Learning")
                            )}
                        </p>

                    </div>

                </div>

                <span class="badge badge-green">
                    Thành công
                </span>

            </div>

            <div class="card-body">

                <div class="compare-topic-box">

                    <p>Chủ đề dự đoán</p>

                    <h2>${escapeHtml(result.topic)}</h2>

                </div>

                <div class="prediction-info-grid">

                    <div class="prediction-info-item">

                        <span>${scoreLabel}</span>

                        <strong>
                            ${escapeHtml(
                                formatPredictionScore(result)
                            )}
                        </strong>

                    </div>

                    <div class="prediction-info-item">

                        <span>Thời gian xử lý</span>

                        <strong>
                            ${escapeHtml(
                                formatDuration(result.processing_time)
                            )}
                        </strong>

                    </div>

                </div>

                <h3 class="prediction-section-title">
                    Top ${topResults.length} chủ đề dự đoán
                </h3>

                <div class="compare-top-list">

                    ${topHtml}

                </div>

                <div class="prediction-note">

                    ${result.score_type === "probability"

                        ? "Xác suất do mô hình ước lượng."

                        : "Điểm quyết định SVM không phải xác suất."
                    }

                </div>

            </div>
        `;

        container.appendChild(card);

    });

}


// 6. BẢNG TỔNG HỢP

function renderComparisonTable(results) {

    const tbody = document.getElementById(
        "compare-table-body"
    );

    tbody.innerHTML = results.map((result, index) => {

        const scoreType =
            result.score_type === "probability"
                ? "Xác suất"
                : "Điểm quyết định";

        return `
            <tr>

                <td>${index + 1}</td>

                <td>
                    <strong>
                        ${escapeHtml(result.model_name)}
                    </strong>
                </td>

                <td>
                    ${escapeHtml(result.model_type || "—")}
                </td>

                <td>
                    <span class="badge badge-blue">
                        ${escapeHtml(result.topic)}
                    </span>
                </td>

                <td>${scoreType}</td>

                <td>
                    ${escapeHtml(formatPredictionScore(result))}
                </td>

                <td>
                    ${escapeHtml(
                        formatDuration(result.processing_time)
                    )}
                </td>

            </tr>
        `;

    }).join("");

}


// 7. BIỂU ĐỒ THỜI GIAN XỬ LÝ

function renderCompareTimeChart(results) {

    if (typeof Chart === "undefined") return;

    if (compareTimeChart) {
        compareTimeChart.destroy();
    }

    compareTimeChart = new Chart(

        document.getElementById("compare-time-chart"),

        {
            type: "bar",

            data: {

                labels: results.map(
                    item => item.model_name
                ),

                datasets: [{

                    label: "Thời gian (giây)",

                    data: results.map(
                        item => Number(item.processing_time)
                    ),

                    backgroundColor: compareColors,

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
                        title: {
                            display: true,
                            text: "Thời gian (giây)"
                        }
                    }

                }

            }

        }

    );

}


// 8. BIỂU ĐỒ PHIẾU DỰ ĐOÁN

function renderCompareVoteChart(results) {

    if (typeof Chart === "undefined") return;

    if (compareVoteChart) {
        compareVoteChart.destroy();
    }

    const votes = new Map();

    results.forEach(result => {

        votes.set(
            result.topic,
            (votes.get(result.topic) || 0) + 1
        );

    });

    compareVoteChart = new Chart(

        document.getElementById("compare-vote-chart"),

        {
            type: "doughnut",

            data: {

                labels: Array.from(votes.keys()),

                datasets: [{

                    data: Array.from(votes.values()),

                    backgroundColor: compareColors,

                    borderColor: "#ffffff",

                    borderWidth: 2

                }]

            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                cutout: "60%",

                plugins: {

                    legend: {
                        position: "bottom"
                    }

                }

            }

        }

    );

}


// 9. HIỂN THỊ TOÀN BỘ KẾT QUẢ

function renderComparison(data) {

    currentComparison = data;

    const results = (data.results || []).filter(
        item => item.success === true
    );

    renderComparisonSummary(data);

    renderComparisonErrors(data.errors || []);

    renderComparisonModels(results);

    renderComparisonTable(results);

    document.getElementById("compare-empty")
        .classList.add("hidden");

    document.getElementById("compare-result")
        .classList.remove("hidden");

    if (typeof Chart !== "undefined") {

        renderCompareTimeChart(results);

        renderCompareVoteChart(results);

    } else {

        showToast(
            "Không tải được thư viện biểu đồ Chart.js.",
            "warning"
        );

    }

}


// 10. SAO CHÉP KẾT QUẢ

async function copyComparison() {

    if (!currentComparison) return;

    const data = currentComparison;

    const lines = [

        "KẾT QUẢ SO SÁNH MÔ HÌNH - VIETTOPIC AI",

        "",

        `Mô hình thành công: ${data.successful_models}/${data.total_models}`,

        `Chủ đề đồng thuận: ${data.consensus_topic || "Không có duy nhất"}`,

        `Tổng thời gian: ${formatDuration(data.processing_time)}`,

        "",

        "KẾT QUẢ TỪNG MÔ HÌNH"

    ];

    (data.results || [])
        .filter(item => item.success === true)
        .forEach((result, index) => {

            lines.push(

                "",

                `${index + 1}. ${result.model_name}`,

                `Chủ đề: ${result.topic}`,

                `Loại điểm: ${result.score_type}`,

                `Điểm: ${formatPredictionScore(result)}`,

                `Thời gian: ${formatDuration(result.processing_time)}`

            );

        });

    lines.push(

        "",

        "VĂN BẢN GỐC",

        data.original_text || ""

    );

    try {

        await navigator.clipboard.writeText(
            lines.join("\n")
        );

        showToast("Đã sao chép kết quả so sánh.");

    } catch (error) {

        showToast(
            "Không thể sao chép kết quả.",
            "error"
        );

    }

}


// 11. XỬ LÝ FORM SO SÁNH

function initComparisonForm() {

    const form = document.getElementById("compare-form");

    const textarea = document.getElementById("compare-text");

    const topK = document.getElementById("compare-top-k");

    const saveCheckbox = document.getElementById("compare-save");

    const submitButton = document.getElementById("compare-submit");

    const exampleButton = document.getElementById("compare-example");

    const clearButton = document.getElementById("compare-clear");

    const copyButton = document.getElementById("compare-copy");

    let isComparing = false;

    textarea.addEventListener(
        "input",
        updateCompareCount
    );

    exampleButton.addEventListener("click", () => {

        textarea.value =
            compareExamples[compareExampleIndex];

        compareExampleIndex =
            (compareExampleIndex + 1) %
            compareExamples.length;

        updateCompareCount();

        resetComparison();

    });

    clearButton.addEventListener("click", () => {

        textarea.value = "";

        updateCompareCount();

        resetComparison();

        textarea.focus();

    });

    copyButton.addEventListener(
        "click",
        copyComparison
    );

    form.addEventListener("submit", async event => {

        event.preventDefault();

        if (isComparing) return;

        const text = textarea.value.trim();

        if (!text) {

            showToast(
                "Vui lòng nhập nội dung cần so sánh.",
                "warning"
            );

            return;
        }

        if (text.length > 20000) {

            showToast(
                "Văn bản không được vượt quá 20.000 ký tự.",
                "warning"
            );

            return;
        }

        const payload = {

            text: text,

            top_k: Number(topK.value),

            save_history: saveCheckbox.checked

        };

        isComparing = true;

        resetComparison();

        setButtonLoading(submitButton, true);

        const controls = [

            textarea,

            topK,

            saveCheckbox,

            exampleButton,

            clearButton

        ];

        controls.forEach(control => {

            control.disabled = true;

        });

        try {

            const result = await apiRequest(

                "/api/compare",

                {
                    method: "POST",
                    body: JSON.stringify(payload)
                }

            );

            if (result.successful_models === 0) {

                throw new Error(
                    "Không có mô hình nào xử lý thành công."
                );

            }

            renderComparison(result);

            if (
                result.successful_models === result.total_models
            ) {

                showToast(
                    "So sánh 4 mô hình thành công!"
                );

            } else {

                showToast(

                    `Có ${result.successful_models}/` +
                    `${result.total_models} mô hình thành công.`,

                    "warning"

                );

            }

        } catch (error) {

            showToast(

                error.message || "Không thể so sánh mô hình.",

                "error"

            );

        } finally {

            isComparing = false;

            setButtonLoading(submitButton, false);

            controls.forEach(control => {

                control.disabled = false;

            });

        }

    });

    updateCompareCount();

}


// 12. KHỞI TẠO TRANG

document.addEventListener("DOMContentLoaded", () => {

    initComparisonForm();

});
