
"use strict";

// VIETTOPIC AI - EXPERIMENTAL METRICS

const metricCharts = {};

const metricColors = [
    "#2563eb",
    "#16a34a",
    "#ea580c",
    "#7c3aed"
];

function metricPercent(value) {
    if (value == null || !Number.isFinite(Number(value))) {
        return "—";
    }
    return (Number(value) * 100).toFixed(2) + "%";
}

function setMetricText(id, value) {
    document.getElementById(id).textContent = value;
}

function drawMetricChart(id, labels, datasets, options = {}) {
    if (metricCharts[id]) {
        metricCharts[id].destroy();
    }

    metricCharts[id] = new Chart(
        document.getElementById(id),
        {
            type: "bar",
            data: {
                labels: labels,
                datasets: datasets
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                ...options
            }
        }
    );
}

// 1. HIEN THI BANG KET QUA

function renderMetricTable(rows) {

    const body = document.getElementById(
        "metric-table-body"
    );

    const bestValues = {};

    const keys = [
        "Accuracy",
        "Precision_Macro",
        "Recall_Macro",
        "F1_Macro",
        "F1_Weighted"
    ];

    keys.forEach(key => {
        bestValues[key] = Math.max(
            ...rows.map(row => Number(row[key]))
        );
    });

    body.innerHTML = rows.map((row, index) => {

        const cells = keys.map(key => {
            const isBest =
                Number(row[key]) === bestValues[key];

            return `
                <td class="${isBest ? "metric-best-value" : ""}">
                    ${metricPercent(row[key])}
                </td>
            `;
        }).join("");

        return `
            <tr class="${index === 0 ? "metric-best-row" : ""}">
                <td>
                    <span class="metric-rank">
                        ${index + 1}
                    </span>
                </td>
                <td>
                    <strong>${escapeHtml(row.Model)}</strong>
                </td>
                ${cells}
            </tr>
        `;

    }).join("");
}

// 2. BANG DU DOAN DUNG VA SAI

function renderMetricCounts(rows) {

    document.getElementById(
        "metric-count-body"
    ).innerHTML = rows.map(row => {

        const errorRate = row.Samples > 0
            ? row.Incorrect_Predictions / row.Samples
            : null;

        return `
            <tr>
                <td>${escapeHtml(row.Model)}</td>
                <td>${formatNumber(row.Samples)}</td>
                <td class="metric-correct">
                    ${formatNumber(row.Correct_Predictions)}
                </td>
                <td class="metric-incorrect">
                    ${formatNumber(row.Incorrect_Predictions)}
                </td>
                <td>${metricPercent(errorRate)}</td>
            </tr>
        `;

    }).join("");
}

// 3. VE BIEU DO

function renderMetricCharts(rows) {

    const labels = rows.map(row =>
        row.Model === "Multinomial Naive Bayes"
            ? "Naive Bayes"
            : row.Model
    );

    const percentOptions = {
        scales: {
            y: {
                beginAtZero: true,
                max: 100,
                ticks: {
                    callback: value => value + "%"
                }
            }
        }
    };

    // Accuracy, Precision, Recall, F1

    const metricKeys = [
        ["Accuracy", "Accuracy"],
        ["Precision_Macro", "Precision"],
        ["Recall_Macro", "Recall"],
        ["F1_Macro", "F1 Macro"]
    ];

    drawMetricChart(
        "metric-performance-chart",
        labels,
        metricKeys.map(([key, name], index) => ({
            label: name,
            data: rows.map(row => row[key] * 100),
            backgroundColor: metricColors[index],
            borderRadius: 4
        })),
        percentOptions
    );

    // F1 Macro

    drawMetricChart(
        "metric-f1-chart",
        labels,
        [{
            label: "F1 Macro (%)",
            data: rows.map(row => row.F1_Macro * 100),
            backgroundColor: metricColors,
            borderRadius: 6
        }],
        {
            indexAxis: "y",
            plugins: {
                legend: { display: false }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        callback: value => value + "%"
                    }
                }
            }
        }
    );

    // Du doan dung va sai

    drawMetricChart(
        "metric-count-chart",
        labels,
        [
            {
                label: "Dự đoán đúng",
                data: rows.map(row => row.Correct_Predictions),
                backgroundColor: "#16a34a"
            },
            {
                label: "Dự đoán sai",
                data: rows.map(row => row.Incorrect_Predictions),
                backgroundColor: "#dc2626"
            }
        ],
        {
            scales: {
                x: { stacked: true },
                y: {
                    stacked: true,
                    beginAtZero: true
                }
            }
        }
    );

    // Ty le sai

    drawMetricChart(
        "metric-error-chart",
        labels,
        [{
            label: "Tỷ lệ sai (%)",
            data: rows.map(row =>
                row.Incorrect_Predictions / row.Samples * 100
            ),
            backgroundColor: "#f87171",
            borderRadius: 6
        }],
        {
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: value => value + "%"
                    }
                }
            }
        }
    );
}

// 4. HIEN THI TOAN BO KET QUA

function renderMetrics(data) {

    const rows = [...(data.metrics || [])];

    if (!rows.length) {
        throw new Error("Không có dữ liệu thực nghiệm.");
    }

    rows.sort((a, b) => b.F1_Macro - a.F1_Macro);

    const best = rows[0];

    const maxAccuracy = Math.max(
        ...rows.map(row => Number(row.Accuracy))
    );

    setMetricText(
        "metric-samples",
        formatNumber(best.Samples)
    );

    setMetricText("metric-models", rows.length);

    setMetricText(
        "metric-accuracy",
        metricPercent(maxAccuracy)
    );

    setMetricText(
        "metric-f1",
        metricPercent(best.F1_Macro)
    );

    setMetricText(
        "metric-best-model",
        best.Model
    );

    setMetricText(
        "metric-best-description",
        `Accuracy: ${metricPercent(best.Accuracy)} | ` +
        `F1 Macro: ${metricPercent(best.F1_Macro)} | ` +
        `Dự đoán đúng: ${formatNumber(best.Correct_Predictions)}`
    );

    setMetricText(
        "metric-dataset-size",
        formatNumber(best.Samples)
    );

    setMetricText(
        "metric-source",
        data.source || "final_4_models_comparison.csv"
    );

    renderMetricTable(rows);
    renderMetricCounts(rows);

    if (typeof Chart !== "undefined") {
        renderMetricCharts(rows);
        setMetricText(
            "metric-status",
            "Đã tải kết quả thực nghiệm thành công."
        );
    } else {
        setMetricText(
            "metric-status",
            "Đã tải số liệu nhưng không tải được Chart.js."
        );
    }
}

// 5. GOI API

async function loadMetrics() {

    const button = document.getElementById(
        "metric-refresh"
    );

    if (button.disabled) return;

    setButtonLoading(button, true);

    try {

        const data = await apiRequest("/api/metrics");

        renderMetrics(data);

    } catch (error) {

        setMetricText(
            "metric-status",
            "Không thể tải kết quả thực nghiệm."
        );

        showToast(
            error.message || "Lỗi tải dữ liệu.",
            "error"
        );

    } finally {

        setButtonLoading(button, false);

    }
}

// 6. KHOI TAO TRANG

document.addEventListener("DOMContentLoaded", () => {

    document.getElementById("metric-refresh")
        .addEventListener("click", loadMetrics);

    loadMetrics();

});
