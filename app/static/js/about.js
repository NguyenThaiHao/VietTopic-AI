
"use strict";

// VIETTOPIC AI - ABOUT PAGE

async function loadAboutMetrics() {

    const accuracyElement = document.getElementById(
        "about-accuracy"
    );

    const resultElement = document.getElementById(
        "about-best-result"
    );

    try {

        const response = await fetch("/api/metrics");

        const payload = await response.json();

        if (!response.ok || !payload.success) {
            throw new Error("Không thể tải kết quả.");
        }

        const rows = payload.data.metrics || [];

        if (!rows.length) {
            throw new Error("Chưa có dữ liệu thực nghiệm.");
        }

        const sortedRows = [...rows].sort(
            (a, b) => b.F1_Macro - a.F1_Macro
        );

        const best = sortedRows[0];

        const maxAccuracy = Math.max(
            ...rows.map(row => Number(row.Accuracy))
        );

        accuracyElement.textContent =
            (maxAccuracy * 100).toFixed(2) + "%";

        resultElement.textContent =
            "Trong kết quả thực nghiệm trên tập Test VNTC, " +
            best.Model +
            " đạt F1 Macro cao nhất với " +
            (best.F1_Macro * 100).toFixed(2) +
            "% và Accuracy đạt " +
            (best.Accuracy * 100).toFixed(2) +
            "%. Kết quả được đánh giá trên " +
            Number(best.Samples).toLocaleString("vi-VN") +
            " văn bản kiểm thử.";

    } catch (error) {

        accuracyElement.textContent = "—";

        resultElement.textContent =
            "Chưa thể tải kết quả thực nghiệm. " +
            "Vui lòng kiểm tra dữ liệu và Backend.";

        console.error(error);
    }
}

document.addEventListener(
    "DOMContentLoaded",
    loadAboutMetrics
);

// END ABOUT PAGE
