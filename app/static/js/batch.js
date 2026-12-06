
"use strict";

// ==========================================================
// VIETTOPIC AI - BATCH CLASSIFICATION
// ==========================================================

const BATCH_MAX_ROWS = 100;
const BATCH_MAX_CHARACTERS = 20000;
const BATCH_MAX_FILE_SIZE = 5 * 1024 * 1024;

let batchHeaders = [];
let batchRows = [];
let currentBatchResult = null;
let currentBatchInput = [];
let batchChart = null;

const batchColors = [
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


// 1. ĐỌC DỮ LIỆU CSV

function parseBatchCSV(content) {

    content = content.replace(/^\uFEFF/, "");

    const rows = [];

    let row = [];
    let field = "";
    let inQuotes = false;

    for (let i = 0; i < content.length; i++) {

        const char = content[i];
        const next = content[i + 1];

        if (inQuotes) {

            if (char === '"' && next === '"') {

                field += '"';
                i++;

            } else if (char === '"') {

                inQuotes = false;

            } else {

                field += char;

            }

        } else if (char === '"' && field === "") {

            inQuotes = true;

        } else if (char === ",") {

            row.push(field);
            field = "";

        } else if (char === "\n" || char === "\r") {

            if (char === "\r" && next === "\n") {
                i++;
            }

            row.push(field);

            if (row.some(value => value.trim() !== "")) {
                rows.push(row);
            }

            row = [];
            field = "";

        } else {

            field += char;

        }

    }

    if (inQuotes) {
        throw new Error("File CSV có dấu ngoặc kép chưa đóng.");
    }

    row.push(field);

    if (row.some(value => value.trim() !== "")) {
        rows.push(row);
    }

    if (rows.length < 2) {

        throw new Error(
            "File CSV phải có tiêu đề và ít nhất một dòng dữ liệu."
        );

    }

    const headers = rows.shift().map(
        value => value.trim()
    );

    if (headers.some(value => !value)) {
        throw new Error("Tên cột CSV không được để trống.");
    }

    if (new Set(headers).size !== headers.length) {
        throw new Error("File CSV có tên cột bị trùng.");
    }

    if (rows.some(item => item.length !== headers.length)) {

        throw new Error(
            "Số cột trong file CSV không đồng nhất. " +
            "Hãy kiểm tra dấu phẩy và dấu ngoặc kép."
        );

    }

    return {
        headers: headers,
        rows: rows
    };

}


// 2. XUẤT FILE CSV

function escapeBatchCSV(value) {

    let text = String(value ?? "");

    // Hạn chế CSV Formula Injection khi mở bằng Excel.
    if (/^[\s]*[=+\-@]/.test(text) || /^[\t\r]/.test(text)) {

        // Giữ nguyên các giá trị số hợp lệ.
        if (!/^-?\d+(\.\d+)?$/.test(text)) {
            text = "'" + text;
        }

    }

    return '"' + text.replace(/"/g, '""') + '"';

}


function downloadBatchCSV(filename, rows) {

    const content = rows.map(row =>
        row.map(escapeBatchCSV).join(",")
    ).join("\r\n");

    const blob = new Blob(
        ["\uFEFF", content],
        { type: "text/csv;charset=utf-8;" }
    );

    const url = URL.createObjectURL(blob);

    const link = document.createElement("a");

    link.href = url;
    link.download = filename;

    document.body.appendChild(link);
    link.click();
    link.remove();

    setTimeout(() => URL.revokeObjectURL(url), 1000);

}


// 3. TẢI FILE MẪU

function downloadSampleCSV() {

    const rows = [

        ["post_id", "text"],

        ["1", "Đội tuyển bóng đá Việt Nam giành chiến thắng trong trận chung kết."],

        ["2", "Bác sĩ khuyến cáo người dân nên khám sức khỏe định kỳ."],

        ["3", "Doanh nghiệp công bố báo cáo tài chính với lợi nhuận tăng mạnh."],

        ["4", "Công an đang điều tra vụ việc vi phạm pháp luật."],

        ["5", "Các nhà khoa học nghiên cứu cấu trúc vật liệu nano."],

        ["6", "Liên hoan phim giới thiệu nhiều tác phẩm điện ảnh mới."],

        ["7", "Công ty công nghệ ra mắt bộ vi xử lý thế hệ mới."],

        ["8", "Các quốc gia tổ chức hội nghị hợp tác quốc tế."],

        ["9", "Cuối tuần cả gia đình cùng nhau nấu ăn và nghỉ ngơi."],

        ["10", "Quốc hội thảo luận chính sách phát triển kinh tế xã hội."]

    ];

    downloadBatchCSV(
        "viettopic_du_lieu_mau.csv",
        rows
    );

}


// 4. XÓA KẾT QUẢ CŨ

function resetBatchResult() {

    currentBatchResult = null;
    currentBatchInput = [];

    document.getElementById("batch-result")
        .classList.add("hidden");

    if (batchChart) {

        batchChart.destroy();
        batchChart = null;

    }

}


function clearBatchData() {

    batchHeaders = [];
    batchRows = [];

    document.getElementById("batch-file").value = "";

    document.getElementById("batch-file-info")
        .textContent = "";

    document.getElementById("batch-column")
        .innerHTML = "";

    document.getElementById("batch-options")
        .classList.add("hidden");

    document.getElementById("batch-preview")
        .classList.add("hidden");

    resetBatchResult();

}


// 5. HIỂN THỊ DỮ LIỆU XEM TRƯỚC

function renderBatchPreview() {

    const head = document.getElementById(
        "batch-preview-head"
    );

    const body = document.getElementById(
        "batch-preview-body"
    );

    head.innerHTML = "<tr>" +

        batchHeaders.map(header =>
            `<th>${escapeHtml(header)}</th>`
        ).join("") +

        "</tr>";

    body.innerHTML = batchRows.slice(0, 5).map(row =>

        "<tr>" +

        row.map(value =>

            `<td>${escapeHtml(value)}</td>`

        ).join("") +

        "</tr>"

    ).join("");

    document.getElementById("batch-preview")
        .classList.remove("hidden");

}


// 6. LẤY DANH SÁCH VĂN BẢN

function getBatchTexts() {

    const columnIndex = Number(
        document.getElementById("batch-column").value
    );

    return batchRows.map((row, index) => ({

        source_row: index + 1,

        text: String(row[columnIndex] ?? "").trim()

    })).filter(item => item.text !== "");

}


function updateBatchDataInfo() {

    const items = getBatchTexts();

    const selectedCount = Math.min(
        items.length,
        BATCH_MAX_ROWS
    );

    const emptyCount = batchRows.length - items.length;

    const tooLongCount = items
        .slice(0, BATCH_MAX_ROWS)
        .filter(item =>
            item.text.length > BATCH_MAX_CHARACTERS
        ).length;

    let message =

        `Tổng số dòng: ${batchRows.length}. ` +

        `Dòng có nội dung: ${items.length}. ` +

        `Dòng trống bỏ qua: ${emptyCount}. ` +

        `Số văn bản sẽ xử lý: ${selectedCount}.`;

    if (items.length > BATCH_MAX_ROWS) {

        message +=
            " Chỉ xử lý 100 văn bản không rỗng đầu tiên.";

    }

    if (tooLongCount > 0) {

        message +=
            ` Có ${tooLongCount} văn bản vượt quá 20.000 ký tự.`;

    }

    document.getElementById(
        "batch-data-info"
    ).textContent = message;

}


// 7. ĐỌC FILE TỪ MÁY TÍNH

async function handleBatchFile(file) {

    resetBatchResult();

    batchHeaders = [];
    batchRows = [];

    document.getElementById("batch-options")
        .classList.add("hidden");

    document.getElementById("batch-preview")
        .classList.add("hidden");

    document.getElementById("batch-file-info")
        .textContent = "";

    if (!file) return;

    if (!file.name.toLowerCase().endsWith(".csv")) {

        throw new Error("Vui lòng chọn file CSV.");

    }

    if (file.size > BATCH_MAX_FILE_SIZE) {

        throw new Error("File CSV không được vượt quá 5 MB.");

    }

    const buffer = await file.arrayBuffer();

    let content;

    try {

        content = new TextDecoder(
            "utf-8",
            { fatal: true }
        ).decode(buffer);

    } catch {

        throw new Error(
            "File không sử dụng UTF-8. " +
            "Hãy lưu lại dưới dạng CSV UTF-8."
        );

    }

    const parsed = parseBatchCSV(content);

    batchHeaders = parsed.headers;
    batchRows = parsed.rows;

    const select = document.getElementById(
        "batch-column"
    );

    select.innerHTML = "";

    batchHeaders.forEach((header, index) => {

        const option = document.createElement("option");

        option.value = index;
        option.textContent = header;

        select.appendChild(option);

    });

    const preferredColumns = [

        "text",
        "content",
        "post",
        "post_text",
        "content_text",
        "nội dung",
        "noi_dung"

    ];

    const preferredIndex = batchHeaders.findIndex(
        header => preferredColumns.includes(
            header.toLowerCase()
        )
    );

    select.value = preferredIndex >= 0
        ? preferredIndex
        : 0;

    document.getElementById(
        "batch-file-info"
    ).textContent =

        `${file.name} | ${batchRows.length} dòng | ` +

        `${(file.size / 1024).toFixed(2)} KB`;

    document.getElementById("batch-options")
        .classList.remove("hidden");

    renderBatchPreview();

    updateBatchDataInfo();

    showToast("Đọc file CSV thành công.");

}


// 8. BIỂU ĐỒ PHÂN BỐ CHỦ ĐỀ

function renderBatchChart(results) {

    const counts = new Map();

    results.filter(item => item.success === true)
        .forEach(item => {

            counts.set(
                item.topic,
                (counts.get(item.topic) || 0) + 1
            );

        });

    const entries = Array.from(counts.entries())
        .sort((a, b) => b[1] - a[1]);

    const note = document.getElementById(
        "batch-chart-note"
    );

    if (!entries.length) {

        note.textContent =
            "Không có văn bản được phân loại thành công.";

        return;

    }

    note.textContent = entries.map(
        ([topic, count]) => `${topic}: ${count}`
    ).join(" | ");

    if (typeof Chart === "undefined") {

        note.textContent +=
            " — Không tải được thư viện Chart.js.";

        return;

    }

    if (batchChart) {
        batchChart.destroy();
    }

    batchChart = new Chart(

        document.getElementById("batch-chart"),

        {

            type: "bar",

            data: {

                labels: entries.map(item => item[0]),

                datasets: [{

                    label: "Số văn bản",

                    data: entries.map(item => item[1]),

                    backgroundColor: batchColors,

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


// 9. HIỂN THỊ KẾT QUẢ

function renderBatchResult(data) {

    currentBatchResult = data;

    document.getElementById(
        "batch-total"
    ).textContent = formatNumber(data.total_texts);

    document.getElementById(
        "batch-success"
    ).textContent = formatNumber(data.successful_texts);

    document.getElementById(
        "batch-failed"
    ).textContent = formatNumber(data.failed_texts);

    document.getElementById(
        "batch-time"
    ).textContent = formatDuration(data.processing_time);

    document.getElementById(
        "batch-result-description"
    ).textContent = `Mô hình: ${data.model_name}`;

    const results = data.results || [];

    const body = document.getElementById(
        "batch-table-body"
    );

    body.innerHTML = results.map((item, index) => {

        const success = item.success === true;

        const input = currentBatchInput[
            Number(item.index || index + 1) - 1
        ];

        const text = item.original_text ||
            input?.text || "";

        const preview = text.length > 250

            ? text.slice(0, 250) + "..."

            : text;

        return `

            <tr>

                <td>${index + 1}</td>

                <td class="batch-text-cell">
                    ${escapeHtml(preview)}
                </td>

                <td>
                    ${escapeHtml(
                        success ? item.topic : "—"
                    )}
                </td>

                <td>
                    ${escapeHtml(
                        success
                            ? formatPredictionScore(item)
                            : "—"
                    )}
                </td>

                <td>
                    ${escapeHtml(
                        success
                            ? formatDuration(item.processing_time)
                            : "—"
                    )}
                </td>

                <td>

                    <span class="badge
                        ${success ? "badge-green" : "badge-red"}">

                        ${success ? "Thành công" : "Thất bại"}

                    </span>

                    ${success ? "" : `
                        <div class="form-hint">
                            ${escapeHtml(item.error || "")}
                        </div>
                    `}

                </td>

            </tr>

        `;

    }).join("");

    const savedCount = data.saved_history?.saved_count;

    document.getElementById(
        "batch-history-notice"
    ).textContent = savedCount != null

        ? `Đã lưu ${savedCount} kết quả vào SQLite.`

        : "Không có kết quả nào được lưu vào lịch sử.";

    document.getElementById("batch-result")
        .classList.remove("hidden");

    renderBatchChart(results);

}


// 10. XUẤT KẾT QUẢ PHÂN LOẠI

function exportBatchResult() {

    if (!currentBatchResult) return;

    const rows = [[

        "stt",
        "source_row",
        "original_text",
        "model",
        "topic",
        "score_type",
        "score",
        "probability_percent",
        "processing_time_seconds",
        "status",
        "error"

    ]];

    (currentBatchResult.results || [])
        .forEach((item, index) => {

            const input = currentBatchInput[
                Number(item.index || index + 1) - 1
            ];

            rows.push([

                index + 1,

                input?.source_row ?? "",

                item.original_text || input?.text || "",

                item.model_name ||
                    currentBatchResult.model_name,

                item.topic || "",

                item.score_type || "",

                item.score ?? "",

                item.probability_percent ?? "",

                item.processing_time ?? "",

                item.success
                    ? "Thành công"
                    : "Thất bại",

                item.error || ""

            ]);

        });

    const timestamp = new Date()
        .toISOString()
        .replace(/[:.]/g, "-");

    downloadBatchCSV(

        `viettopic_ket_qua_${timestamp}.csv`,

        rows

    );

    showToast("Đã tạo file kết quả CSV.");

}


// 11. XỬ LÝ FORM

function initBatchForm() {

    const form = document.getElementById("batch-form");

    const fileInput = document.getElementById("batch-file");

    const columnSelect = document.getElementById("batch-column");

    const modelSelect = document.getElementById("batch-model");

    const saveCheckbox = document.getElementById("batch-save");

    const submitButton = document.getElementById("batch-submit");

    const clearButton = document.getElementById("batch-clear");

    let isProcessing = false;

    fileInput.addEventListener("change", async () => {

        fileInput.disabled = true;

        try {

            await handleBatchFile(fileInput.files[0]);

        } catch (error) {

            clearBatchData();

            showToast(error.message, "error");

        } finally {

            fileInput.disabled = false;

        }

    });

    columnSelect.addEventListener("change", () => {

        resetBatchResult();

        updateBatchDataInfo();

    });

    clearButton.addEventListener(
        "click",
        clearBatchData
    );

    document.getElementById("download-sample")
        .addEventListener("click", downloadSampleCSV);

    document.getElementById("batch-export")
        .addEventListener("click", exportBatchResult);

    form.addEventListener("submit", async event => {

        event.preventDefault();

        if (isProcessing) return;

        const items = getBatchTexts()
            .slice(0, BATCH_MAX_ROWS);

        if (!items.length) {

            showToast(
                "Không có văn bản hợp lệ để phân loại.",
                "warning"
            );

            return;

        }

        if (items.some(item =>
            item.text.length > BATCH_MAX_CHARACTERS
        )) {

            showToast(
                "Có văn bản vượt quá 20.000 ký tự. " +
                "Vui lòng kiểm tra lại file CSV.",
                "warning"
            );

            return;

        }

        const payload = {

            texts: items.map(item => item.text),

           model_key: "logistic_regression",

            top_k: 5,

            save_history: saveCheckbox.checked

        };

        isProcessing = true;

        resetBatchResult();

        currentBatchInput = items;

        setButtonLoading(submitButton, true);

        const controls = [

            fileInput,
            columnSelect,
            modelSelect,
            saveCheckbox,
            clearButton

        ];

        controls.forEach(control => {

            control.disabled = true;

        });

        try {

            const result = await apiRequest(

                "/api/batch",

                {

                    method: "POST",

                    body: JSON.stringify(payload)

                }

            );

            renderBatchResult(result);

            showToast(

                `Đã xử lý ${result.total_texts} văn bản. ` +

                `Thành công: ${result.successful_texts}.`,

                result.failed_texts > 0
                    ? "warning"
                    : "success"

            );

        } catch (error) {

            showToast(

                error.message ||
                    "Không thể phân loại hàng loạt.",

                "error"

            );

        } finally {

            isProcessing = false;

            setButtonLoading(submitButton, false);

            controls.forEach(control => {

                control.disabled = false;

            });

        }

    });

}


// 12. KHỞI TẠO TRANG

document.addEventListener("DOMContentLoaded", () => {

    initBatchForm();

});
