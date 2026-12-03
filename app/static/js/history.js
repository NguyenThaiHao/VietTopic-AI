
"use strict";

// ==========================================================
// VIETTOPIC AI - PREDICTION HISTORY
// ==========================================================

let historyPage = 1;
let historyTotalPages = 1;
let historyLoading = false;
let historyMutating = false;

const historyModeNames = {
    single: "Phân loại đơn",
    compare: "So sánh",
    batch: "Hàng loạt"
};


// 1. ĐỊNH DẠNG THỜI GIAN

function formatHistoryDate(value) {

    if (!value) return "—";

    const raw = String(value).replace(" ", "T");

    // SQLite CURRENT_TIMESTAMP sử dụng UTC.
    const normalized = /Z$|[+-]\d{2}:\d{2}$/.test(raw)
        ? raw
        : raw + "Z";

    const date = new Date(normalized);

    if (Number.isNaN(date.getTime())) {
        return String(value);
    }

    return date.toLocaleString("vi-VN", {
        timeZone: "Asia/Ho_Chi_Minh"
    });

}


// 2. LẤY BỘ LỌC

function getHistoryFilters() {

    return {

        keyword: document.getElementById(
            "history-keyword"
        ).value.trim(),

        model_key: document.getElementById(
            "history-model"
        ).value,

        topic: document.getElementById(
            "history-topic"
        ).value,

        page_size: Number(
            document.getElementById(
                "history-page-size"
            ).value
        )

    };

}


// 3. HIỂN THỊ BẢNG LỊCH SỬ

function renderHistoryTable(items) {

    const body = document.getElementById(
        "history-table-body"
    );

    const empty = document.getElementById(
        "history-empty"
    );

    body.innerHTML = "";

    if (!items.length) {

        empty.classList.remove("hidden");
        return;

    }

    empty.classList.add("hidden");

    body.innerHTML = items.map(item => {

        const originalText = String(
            item.original_text || ""
        );

        const preview = originalText.length > 150
            ? originalText.slice(0, 150) + "..."
            : originalText;

        const scoreType =
            item.score_type === "probability"
                ? "Xác suất"
                : "Điểm quyết định SVM";

        const id = Number(item.id);

        return `

            <tr>

                <td>${id}</td>

                <td class="history-text-cell">
                    ${escapeHtml(preview)}
                </td>

                <td class="history-model-cell">
                    ${escapeHtml(item.model_name || "—")}
                </td>

                <td>
                    <span class="badge badge-blue">
                        ${escapeHtml(item.topic || "—")}
                    </span>
                </td>

                <td>

                    <strong>
                        ${escapeHtml(formatPredictionScore(item))}
                    </strong>

                    <span class="history-score-type">
                        ${scoreType}
                    </span>

                </td>

                <td>
                    ${escapeHtml(
                        historyModeNames[item.prediction_mode] ||
                        item.prediction_mode ||
                        "—"
                    )}
                </td>

                <td>
                    ${escapeHtml(
                        formatHistoryDate(item.created_at)
                    )}
                </td>

                <td>

                    <div class="history-actions">

                        <button type="button"
                                class="history-action-button
                                       history-view-button"
                                data-action="view"
                                data-id="${id}"
                                title="Xem chi tiết"
                                aria-label="Xem chi tiết">

                            <i class="bi bi-eye"></i>

                        </button>

                        <button type="button"
                                class="history-action-button
                                       history-delete-button"
                                data-action="delete"
                                data-id="${id}"
                                title="Xóa kết quả"
                                aria-label="Xóa kết quả">

                            <i class="bi bi-trash"></i>

                        </button>

                    </div>

                </td>

            </tr>

        `;

    }).join("");

}


// 4. CẬP NHẬT PHÂN TRANG

function renderHistoryPagination(data) {

    historyPage = Number(data.page) || 1;

    historyTotalPages = Math.max(
        1,
        Number(data.total_pages) || 1
    );

    const total = Number(data.total) || 0;

    const pageSize = Number(data.page_size) || 20;

    const start = total === 0
        ? 0
        : (historyPage - 1) * pageSize + 1;

    const end = Math.min(
        historyPage * pageSize,
        total
    );

    document.getElementById(
        "history-summary"
    ).textContent =
        `Tìm thấy ${formatNumber(total)} kết quả.`;

    document.getElementById(
        "history-page-info"
    ).textContent =
        `Hiển thị ${start}–${end} / ${total} kết quả`;

    document.getElementById(
        "history-current-page"
    ).textContent = historyPage;

    document.getElementById(
        "history-prev"
    ).disabled = historyPage <= 1;

    document.getElementById(
        "history-next"
    ).disabled = historyPage >= historyTotalPages;

}


// 5. TẢI DỮ LIỆU TỪ API

async function loadHistory(page = 1) {

    if (historyLoading) return;

    historyLoading = true;

    const filters = getHistoryFilters();

    const params = new URLSearchParams({

        page: String(page),

        page_size: String(filters.page_size)

    });

    if (filters.keyword) {
        params.set("keyword", filters.keyword);
    }

    if (filters.model_key) {
        params.set("model_key", filters.model_key);
    }

    if (filters.topic) {
        params.set("topic", filters.topic);
    }

    const refreshButton = document.getElementById(
        "history-refresh"
    );

    const controls = Array.from(
        document.querySelectorAll(
            "#history-filter-form input, " +
            "#history-filter-form select, " +
            "#history-filter-form button"
        )
    );

    controls.forEach(control => {
        control.disabled = true;
    });

    document.getElementById(
        "history-prev"
    ).disabled = true;

    document.getElementById(
        "history-next"
    ).disabled = true;

    setButtonLoading(refreshButton, true);

    try {

        let data = await apiRequest(
            `/api/history?${params.toString()}`
        );

        const lastPage = Math.max(
            1,
            Number(data.total_pages) || 1
        );

        // Quay về trang cuối nếu trang hiện tại
        // không còn dữ liệu sau khi xóa.

        if (page > lastPage) {

            params.set("page", String(lastPage));

            data = await apiRequest(
                `/api/history?${params.toString()}`
            );

        }

        renderHistoryTable(data.items || []);

        renderHistoryPagination(data);

    } catch (error) {

        showToast(
            error.message || "Không thể tải lịch sử.",
            "error"
        );

    } finally {

        historyLoading = false;

        setButtonLoading(refreshButton, false);

        controls.forEach(control => {
            control.disabled = false;
        });

        document.getElementById(
            "history-prev"
        ).disabled = historyPage <= 1;

        document.getElementById(
            "history-next"
        ).disabled = historyPage >= historyTotalPages;

    }

}


// 6. HIỂN THỊ CHI TIẾT

function renderHistoryDetail(data) {

    document.getElementById(
        "history-detail-id"
    ).textContent = `Mã kết quả: #${data.id}`;

    const scoreLabel =
        data.score_type === "probability"
            ? "Xác suất dự đoán"
            : "Điểm quyết định SVM";

    const topResults = data.top_predictions || [];

    const topHtml = topResults.map((item, index) => `

        <div class="compare-top-item">

            <div class="compare-top-name">

                <span class="prediction-rank-number">
                    ${index + 1}
                </span>

                <strong>
                    ${escapeHtml(item.topic || "—")}
                </strong>

            </div>

            <strong>
                ${escapeHtml(formatPredictionScore(item))}
            </strong>

        </div>

    `).join("");

    const information = [

        ["Mô hình", data.model_name],

        [scoreLabel, formatPredictionScore(data)],

        ["Thời gian xử lý",
            formatDuration(data.processing_time)],

        ["Số ký tự", data.character_count],

        ["Số từ", data.word_count],

        ["Hình thức phân loại",
            historyModeNames[data.prediction_mode] ||
            data.prediction_mode],

        ["Thời gian tạo",
            formatHistoryDate(data.created_at)]

    ];

    if (data.token_count != null) {

        information.push([
            "Số token PhoBERT",
            data.token_count
        ]);

    }

    const infoHtml = information.map(
        ([label, value]) => `

        <div class="prediction-info-item">

            <span>${escapeHtml(String(label))}</span>

            <strong>
                ${escapeHtml(String(value ?? "—"))}
            </strong>

        </div>

    `).join("");

    document.getElementById(
        "history-detail-content"
    ).innerHTML = `

        <div class="prediction-highlight">

            <p>Chủ đề dự đoán</p>

            <h2>${escapeHtml(data.topic || "—")}</h2>

        </div>

        <div class="history-detail-grid">

            ${infoHtml}

        </div>

        <div class="history-detail-section">

            <h3>Top ${topResults.length} chủ đề dự đoán</h3>

            <div class="compare-top-list">

                ${topHtml}

            </div>

        </div>

        <div class="prediction-note">

            ${data.score_type === "probability"

                ? "Xác suất do mô hình ước lượng."

                : "Điểm quyết định SVM không phải xác suất."
            }

        </div>

        <div class="history-detail-section">

            <h3>1. Văn bản gốc</h3>

            <div class="preprocessing-text">

                ${escapeHtml(data.original_text || "")}

            </div>

        </div>

        <div class="history-detail-section">

            <h3>2. Văn bản sau làm sạch</h3>

            <div class="preprocessing-text">

                ${escapeHtml(data.cleaned_text || "")}

            </div>

        </div>

        <div class="history-detail-section">

            <h3>3. Văn bản sau tách từ VnCoreNLP</h3>

            <div class="preprocessing-text segmented-text">

                ${escapeHtml(data.segmented_text || "")}

            </div>

        </div>

    `;

}


// 7. XEM CHI TIẾT KẾT QUẢ

async function viewHistoryDetail(id) {

    try {

        const data = await apiRequest(
            `/api/history/${id}`
        );

        renderHistoryDetail(data);

        const modal = document.getElementById(
            "history-detail-modal"
        );

        if (!modal.open) {
            modal.showModal();
        }

    } catch (error) {

        showToast(
            error.message || "Không thể xem chi tiết.",
            "error"
        );

    }

}


// 8. XÓA MỘT KẾT QUẢ

async function deleteHistoryItem(id) {

    if (historyMutating || historyLoading) return;

    const confirmed = window.confirm(

        `Bạn có chắc muốn xóa kết quả #${id} không?\n` +
        "Dữ liệu đã xóa không thể khôi phục."

    );

    if (!confirmed) return;

    historyMutating = true;

    try {

        await apiRequest(
            `/api/history/${id}`,
            {
                method: "DELETE"
            }
        );

        showToast("Đã xóa kết quả phân loại.");

        await loadHistory(historyPage);

    } catch (error) {

        showToast(
            error.message || "Không thể xóa kết quả.",
            "error"
        );

    } finally {

        historyMutating = false;

    }

}


// 9. XÓA TOÀN BỘ LỊCH SỬ

async function deleteAllHistory() {

    if (historyMutating || historyLoading) return;

    const confirmed = window.confirm(

        "Bạn có chắc muốn xóa TOÀN BỘ lịch sử phân loại?\n\n" +

        "Thao tác này sẽ xóa tất cả kết quả trong SQLite, " +

        "kể cả những kết quả không nằm trong bộ lọc hiện tại.\n\n" +

        "Dữ liệu đã xóa không thể khôi phục."

    );

    if (!confirmed) return;

    historyMutating = true;

    const button = document.getElementById(
        "history-delete-all"
    );

    setButtonLoading(button, true);

    try {

        const data = await apiRequest(

            "/api/history",

            {
                method: "DELETE",

                body: JSON.stringify({
                    confirm: true
                })
            }

        );

        showToast(
            `Đã xóa ${data.deleted_count} kết quả.`
        );

        await loadHistory(1);

    } catch (error) {

        showToast(
            error.message || "Không thể xóa lịch sử.",
            "error"
        );

    } finally {

        historyMutating = false;

        setButtonLoading(button, false);

    }

}


// 10. KHỞI TẠO SỰ KIỆN

function initHistoryPage() {

    const form = document.getElementById(
        "history-filter-form"
    );

    const modal = document.getElementById(
        "history-detail-modal"
    );

    form.addEventListener("submit", event => {

        event.preventDefault();

        loadHistory(1);

    });

    document.getElementById("history-reset")
        .addEventListener("click", () => {

            form.reset();

            loadHistory(1);

        });

    document.getElementById("history-refresh")
        .addEventListener("click", () => {

            loadHistory(historyPage);

        });

    document.getElementById("history-page-size")
        .addEventListener("change", () => {

            loadHistory(1);

        });

    document.getElementById("history-prev")
        .addEventListener("click", () => {

            if (historyPage > 1) {

                loadHistory(historyPage - 1);

            }

        });

    document.getElementById("history-next")
        .addEventListener("click", () => {

            if (historyPage < historyTotalPages) {

                loadHistory(historyPage + 1);

            }

        });

    document.getElementById("history-table-body")
        .addEventListener("click", event => {

            const button = event.target.closest(
                "button[data-action]"
            );

            if (!button) return;

            const id = Number(button.dataset.id);

            if (!Number.isInteger(id) || id <= 0) {
                return;
            }

            if (button.dataset.action === "view") {

                viewHistoryDetail(id);

            } else if (button.dataset.action === "delete") {

                deleteHistoryItem(id);

            }

        });

    document.getElementById("history-delete-all")
        .addEventListener("click", deleteAllHistory);

    document.getElementById("history-close-modal")
        .addEventListener("click", () => {

            modal.close();

        });

    document.getElementById("history-close-footer")
        .addEventListener("click", () => {

            modal.close();

        });

    loadHistory(1);

}


// 11. KHỞI TẠO TRANG

document.addEventListener("DOMContentLoaded", () => {

    initHistoryPage();

});
