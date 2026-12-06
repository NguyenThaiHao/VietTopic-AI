
// ==========================================================
// VIETTOPIC AI - PREDICTION PAGE
// ==========================================================

"use strict";

let currentPrediction = null;
let exampleIndex = 0;


// 1. THÔNG TIN MÔ HÌNH

const modelDescriptions = {

    linear_svm:
        "Linear SVM sử dụng đặc trưng TF-IDF và máy vector " +
        "hỗ trợ tuyến tính để phân loại văn bản. " +
        "Kết quả hiển thị điểm quyết định, không phải xác suất.",

    logistic_regression:
        "Logistic Regression sử dụng đặc trưng TF-IDF " +
        "để phân loại văn bản và ước lượng xác suất " +
        "thuộc từng nhóm chủ đề.",

    naive_bayes:
        "Multinomial Naive Bayes sử dụng định lý Bayes " +
        "và đặc trưng TF-IDF để xác định chủ đề văn bản.",

    phobert:
        "PhoBERT là mô hình ngôn ngữ được huấn luyện " +
        "cho tiếng Việt, có khả năng biểu diễn ngữ cảnh " +
        "và được tinh chỉnh cho bài toán phân loại 10 chủ đề."

};


// 2. VĂN BẢN MẪU

const predictionExamples = [

    "Quốc hội thảo luận các chính sách phát triển " +
    "kinh tế xã hội và nâng cao chất lượng đời sống nhân dân.",

    "Cuối tuần này cả gia đình cùng nhau nấu ăn, " +
    "dọn dẹp nhà cửa và dành thời gian nghỉ ngơi.",

    "Các nhà khoa học phát hiện một phương pháp mới " +
    "giúp nghiên cứu cấu trúc của vật liệu nano.",

    "Doanh nghiệp công bố báo cáo tài chính quý mới " +
    "với doanh thu và lợi nhuận tăng trưởng mạnh.",

    "Cơ quan công an đang điều tra vụ việc vi phạm " +
    "pháp luật và thu thập chứng cứ liên quan.",

    "Bác sĩ khuyến cáo người dân nên khám sức khỏe " +
    "định kỳ và duy trì chế độ dinh dưỡng hợp lý.",

    "Các quốc gia tổ chức hội nghị quốc tế nhằm " +
    "thảo luận về quan hệ ngoại giao và hợp tác toàn cầu.",

    "Đội tuyển bóng đá Việt Nam giành chiến thắng " +
    "trong trận chung kết sau màn trình diễn ấn tượng.",

    "Liên hoan phim giới thiệu nhiều tác phẩm điện ảnh " +
    "và tôn vinh những đóng góp của các nghệ sĩ.",

    "Công ty công nghệ ra mắt bộ vi xử lý mới " +
    "với hiệu năng cao và khả năng tiết kiệm điện."

];


// 3. CẬP NHẬT BỘ ĐẾM

function updatePredictionCount() {

    const text = document.getElementById(
        "predict-text"
    ).value;

    const words = text.trim()
        ? text.trim().split(/\s+/).length
        : 0;

    document.getElementById(
        "predict-char-count"
    ).textContent = formatNumber(text.length);

    document.getElementById(
        "predict-word-count"
    ).textContent = formatNumber(words);

}


// 4. CẬP NHẬT MÔ TẢ MÔ HÌNH

function updateModelDescription() {

    const model = document.getElementById(
        "predict-model"
    ).value;

    document.getElementById(
        "model-description"
    ).textContent = modelDescriptions[model] || "";

}


// 5. XÓA KẾT QUẢ HIỂN THỊ

function resetPredictionResult() {

    currentPrediction = null;

    document.getElementById("prediction-empty")
        .classList.remove("hidden");

    document.getElementById("prediction-result")
        .classList.add("hidden");

    document.getElementById("preprocessing-section")
        .classList.add("hidden");

    document.getElementById("copy-result")
        .classList.add("hidden");

}


// 6. HIỂN THỊ TOP K CHỦ ĐỀ

function renderTopPredictions(result) {

    const items = result.top_predictions || [];

    const container = document.getElementById(
        "prediction-top-results"
    );

    const isProbability =
        result.score_type === "probability";

    container.innerHTML = "";

    document.getElementById(
        "top-results-title"
    ).textContent = `Top ${items.length} chủ đề dự đoán`;

    // Chuẩn hóa chiều dài thanh điểm SVM
    // chỉ để trực quan hóa, không phải xác suất.

    const maxAbsScore = Math.max(
        ...items.map(item =>
            Math.abs(Number(item.score) || 0)
        ),
        0.000001
    );

    items.forEach((item, index) => {

        const row = document.createElement("div");

        row.className = "prediction-rank";

        const header = document.createElement("div");

        header.className = "prediction-rank-header";

        const name = document.createElement("div");

        name.className = "prediction-rank-name";

        const rank = document.createElement("span");

        rank.className = "prediction-rank-number";

        rank.textContent = index + 1;

        const topic = document.createElement("strong");

        topic.textContent = item.topic;

        name.append(rank, topic);

        const score = document.createElement("strong");

        score.textContent = formatPredictionScore(item);

        header.append(name, score);

        const progress = document.createElement("div");

        progress.className = "prediction-progress";

        const fill = document.createElement("div");

        fill.className =
            "prediction-progress-fill" +
            (index === 0 ? " best" : "");

        if (isProbability) {

            const percentage = Math.max(
                0,
                Math.min(
                    100,
                    Number(item.probability_percent) || 0
                )
            );

            fill.style.left = "0%";
            fill.style.width = `${percentage}%`;

        } else {

            const value = Number(item.score) || 0;

            const width =
                Math.abs(value) / maxAbsScore * 50;

            fill.style.width = `${width}%`;

            fill.style.left = value >= 0
                ? "50%"
                : `${50 - width}%`;

            const zeroLine = document.createElement("div");

            zeroLine.className = "prediction-zero-line";

            progress.appendChild(zeroLine);

        }

        progress.appendChild(fill);

        row.append(header, progress);

        container.appendChild(row);

    });

    document.getElementById(
        "score-explanation"
    ).textContent = isProbability

        ? "Các giá trị phần trăm là xác suất do mô hình " +
          "ước lượng, không đảm bảo dự đoán luôn chính xác."

        : "Linear SVM sử dụng điểm quyết định. " +
          "Điểm có thể âm hoặc dương. " +
          "Vạch giữa biểu đồ biểu thị giá trị 0. " +
          "Độ dài thanh được chuẩn hóa để trực quan hóa " +
          "và không phải xác suất phần trăm.";

}


// 7. HIỂN THỊ KẾT QUẢ PHÂN LOẠI

function renderPredictionResult(result) {

    currentPrediction = result;

    document.getElementById(
        "prediction-topic"
    ).textContent = result.topic;

    document.getElementById(
        "prediction-model-name"
    ).textContent = result.model_name;

    document.getElementById(
        "prediction-score-label"
    ).textContent = result.score_type === "probability"
        ? "Xác suất dự đoán"
        : "Điểm quyết định SVM";

    document.getElementById(
        "prediction-score"
    ).textContent = formatPredictionScore(result);

    document.getElementById(
        "prediction-time"
    ).textContent = formatDuration(result.processing_time);

    document.getElementById(
        "prediction-characters"
    ).textContent = formatNumber(result.character_count);

    document.getElementById(
        "prediction-words"
    ).textContent = formatNumber(result.word_count);


    // Thông tin riêng của PhoBERT

    const tokenInfo = document.getElementById("token-info");

    const deviceInfo = document.getElementById("device-info");

    tokenInfo.classList.add("hidden");

    deviceInfo.classList.add("hidden");

    if (result.model_key === "phobert") {

        if (result.token_count != null) {

            tokenInfo.classList.remove("hidden");

            document.getElementById(
                "prediction-tokens"
            ).textContent = formatNumber(result.token_count);

        }

        if (result.device) {

            deviceInfo.classList.remove("hidden");

            document.getElementById(
                "prediction-device"
            ).textContent = String(result.device).toUpperCase();

        }

    }


    // Top K chủ đề

    renderTopPredictions(result);


    // Hiển thị tiền xử lý

    document.getElementById(
        "original-text"
    ).textContent = result.original_text || "";

    document.getElementById(
        "cleaned-text"
    ).textContent = result.cleaned_text || "";

    document.getElementById(
        "segmented-text"
    ).textContent = result.segmented_text || "";


    // Trạng thái lưu lịch sử

    document.getElementById(
        "history-notice"
    ).textContent = result.history_id != null

        ? `Kết quả đã được lưu vào lịch sử. Mã: ${result.history_id}`

        : "Kết quả không được lưu vào lịch sử.";


    // Hiển thị các vùng kết quả

    document.getElementById("prediction-empty")
        .classList.add("hidden");

    document.getElementById("prediction-result")
        .classList.remove("hidden");

    document.getElementById("preprocessing-section")
        .classList.remove("hidden");

    document.getElementById("copy-result")
        .classList.remove("hidden");

}


// 8. SAO CHÉP KẾT QUẢ

async function copyPredictionResult() {

    if (!currentPrediction) return;

    const result = currentPrediction;

    const scoreLabel = result.score_type === "probability"
        ? "Xác suất dự đoán"
        : "Điểm quyết định SVM";

    const topResults = (result.top_predictions || [])
        .map((item, index) =>
            `${index + 1}. ${item.topic}: ` +
            formatPredictionScore(item)
        )
        .join("\n");

    const content = [
        "KẾT QUẢ PHÂN LOẠI - VIETTOPIC AI",
        "",
        `Chủ đề: ${result.topic}`,
        `Mô hình: ${result.model_name}`,
        `${scoreLabel}: ${formatPredictionScore(result)}`,
        `Thời gian: ${formatDuration(result.processing_time)}`,
        "",
        "TOP CHỦ ĐỀ DỰ ĐOÁN",
        topResults,
        "",
        "VĂN BẢN GỐC",
        result.original_text || ""
    ].join("\n");

    try {

        await navigator.clipboard.writeText(content);

        showToast("Đã sao chép kết quả phân loại.");

    } catch (error) {

        showToast(
            "Không thể sao chép kết quả.",
            "error"
        );

    }

}


// 9. XỬ LÝ FORM PHÂN LOẠI

function initPredictionForm() {

    const form = document.getElementById("predict-form");

    const textarea = document.getElementById("predict-text");

    const modelSelect = document.getElementById("predict-model");

    const topKSelect = document.getElementById("predict-top-k");

    const saveCheckbox = document.getElementById("predict-save");

    const submitButton = document.getElementById("predict-submit");

    const exampleButton = document.getElementById("predict-example");

    const clearButton = document.getElementById("predict-clear");

    const copyButton = document.getElementById("copy-result");

    let isPredicting = false;


    textarea.addEventListener(
        "input",
        updatePredictionCount
    );

    modelSelect.addEventListener(
        "change",
        updateModelDescription
    );


    // Nút văn bản mẫu

    exampleButton.addEventListener("click", () => {

        textarea.value = predictionExamples[exampleIndex];

        exampleIndex =
            (exampleIndex + 1) % predictionExamples.length;

        updatePredictionCount();

        resetPredictionResult();

    });


    // Nút xóa

    clearButton.addEventListener("click", () => {

        textarea.value = "";

        updatePredictionCount();

        resetPredictionResult();

        textarea.focus();

    });


    // Nút sao chép

    copyButton.addEventListener(
        "click",
        copyPredictionResult
    );


    // Gửi yêu cầu dự đoán

    form.addEventListener("submit", async event => {

        event.preventDefault();

        if (isPredicting) return;

        const text = textarea.value.trim();

        if (!text) {

            showToast(
                "Vui lòng nhập nội dung cần phân loại.",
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

           model_key: "logistic_regression",

            top_k: Number(topKSelect.value),

            save_history: saveCheckbox.checked

        };

        isPredicting = true;

        resetPredictionResult();

        setButtonLoading(submitButton, true);

        const controls = [
            textarea,
            modelSelect,
            topKSelect,
            saveCheckbox,
            exampleButton,
            clearButton
        ];

        controls.forEach(control => {
            control.disabled = true;
        });

        try {

            const result = await apiRequest(
                "/api/predict",
                {
                    method: "POST",
                    body: JSON.stringify(payload)
                }
            );

            if (!result.success) {

                throw new Error(
                    "Phân loại văn bản không thành công."
                );

            }

            renderPredictionResult(result);

            showToast("Phân loại văn bản thành công!");

        } catch (error) {

            showToast(
                error.message || "Không thể phân loại văn bản.",
                "error"
            );

        } finally {

            isPredicting = false;

            setButtonLoading(submitButton, false);

            controls.forEach(control => {
                control.disabled = false;
            });

        }

    });

    updatePredictionCount();

    updateModelDescription();

}


// 10. KHỞI TẠO TRANG

document.addEventListener("DOMContentLoaded", () => {

    initPredictionForm();

});
