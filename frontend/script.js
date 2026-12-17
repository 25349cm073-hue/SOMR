
// ==========================================
// SOMR - FRONTEND JAVASCRIPT
// Backend API Connection
// ==========================================

const API_BASE = "https://somr-backend.onrender.com";
// HTML Elements
const connectionStatus = document.getElementById("connection-status");
const totalRecordsElement = document.getElementById("total-records");
const ramUsageElement = document.getElementById("ram-usage");
const analysisResult = document.getElementById("analysis-result");
const classificationRecords = document.getElementById("classification-records");
const monitorDetails = document.getElementById("monitor-details");

// ==========================================
// API REQUEST FUNCTION
// ==========================================

async function apiRequest(endpoint, options = {}) {
    const response = await fetch(`${API_BASE}${endpoint}`, options);

    if (!response.ok) {
        const errorText = await response.text();
        throw new Error(`API Error ${response.status}: ${errorText}`);
    }

    return response.json();
}

// ==========================================
// BACKEND CONNECTION CHECK
// ==========================================

async function checkBackend() {
    try {
        const data = await apiRequest("/health");

        connectionStatus.textContent =
            data.status === "healthy" ? "Connected" : "Backend available";

        connectionStatus.style.color = "#4ade80";

    } catch (error) {
        connectionStatus.textContent = "Disconnected";
        connectionStatus.style.color = "#fb7185";

        console.error("Backend connection failed:", error);
    }
}

// ==========================================
// DISPLAY ANALYSIS RESULT
// ==========================================

function displayResult(title, data) {
    analysisResult.textContent =
        title + "\n\n" + JSON.stringify(data, null, 2);

    analysisResult.scrollIntoView({
        behavior: "smooth",
        block: "nearest"
    });
}

// ==========================================
// TEXT ANALYSIS
// ==========================================

document.getElementById("analyze-text").addEventListener("click", async () => {
    const text = document.getElementById("text-input").value.trim();

    if (!text) {
        alert("Please enter some text first.");
        return;
    }

    const button = document.getElementById("analyze-text");

    try {
        button.disabled = true;
        button.textContent = "Analyzing...";

        const data = await apiRequest("/analyze", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ text })
        });

        displayResult("TEXT ANALYSIS SUCCESS", data);

        await refreshDashboard();

    } catch (error) {
        displayResult("TEXT ANALYSIS FAILED", {
            error: error.message
        });

    } finally {
        button.disabled = false;
        button.textContent = "Analyze Text";
    }
});

// ==========================================
// FILE UPLOAD AND ANALYSIS
// ==========================================

async function analyzeFile(type) {
    const fileInput = document.getElementById(`${type}-file`);
    const button = document.getElementById(`analyze-${type}`);
    const file = fileInput.files[0];

    if (!file) {
        alert(`Please select a ${type} file first.`);
        return;
    }

    const endpoints = {
        image: "/analyze-image",
        audio: "/analyze-audio",
        video: "/analyze-video"
    };

    try {
        button.disabled = true;
        button.textContent = "Processing...";

        const formData = new FormData();
        formData.append("file", file);

        const data = await apiRequest(endpoints[type], {
            method: "POST",
            body: formData
        });

        displayResult(
            `${type.toUpperCase()} ANALYSIS SUCCESS`,
            data
        );

        await refreshDashboard();

    } catch (error) {
        displayResult(
            `${type.toUpperCase()} ANALYSIS FAILED`,
            { error: error.message }
        );

    } finally {
        button.disabled = false;
        button.textContent =
            `Analyze ${type.charAt(0).toUpperCase() + type.slice(1)}`;
    }
}

// Connect file analysis buttons

document.getElementById("analyze-image")
    .addEventListener("click", () => analyzeFile("image"));

document.getElementById("analyze-audio")
    .addEventListener("click", () => analyzeFile("audio"));

document.getElementById("analyze-video")
    .addEventListener("click", () => analyzeFile("video"));

// ==========================================
// LOAD ALL RECORDS
// ==========================================

async function loadAllRecords() {
    const endpoints = [
        "/records",
        "/image-records",
        "/audio-records",
        "/video-records"
    ];

    const results = await Promise.allSettled(
        endpoints.map(endpoint => apiRequest(endpoint))
    );

    let total = 0;

    results.forEach(result => {
        if (result.status === "fulfilled") {
            const data = result.value;
            total += Array.isArray(data)
                ? data.length
                : (data.total_records ??
                   data.records?.length ??
                   data.total ??
                   0);
        }
    });

    totalRecordsElement.textContent = total;
}

// ==========================================
// MEMORY CLASSIFICATION
// ==========================================

async function loadClassifications() {
    try {
        const data = await apiRequest("/memory-classifications");

        const records = data.records || [];

        const counts = {
            HOT: 0,
            WARM: 0,
            COLD: 0
        };

        records.forEach(record => {
            const category = String(
                record.memory_classification || ""
            ).toUpperCase();

            if (Object.hasOwn(counts, category)) {
                counts[category]++;
            }
        });

        const cards = document.querySelectorAll(".memory-card");

        if (cards.length >= 3) {
            cards[0].querySelector("h2").textContent =
                `HOT: ${counts.HOT}`;

            cards[1].querySelector("h2").textContent =
                `WARM: ${counts.WARM}`;

            cards[2].querySelector("h2").textContent =
                `COLD: ${counts.COLD}`;
        }

        if (records.length === 0) {
            classificationRecords.textContent =
                "No memory classification records available yet.";
            return;
        }

        const table = document.createElement("table");
        table.style.width = "100%";
        table.style.borderCollapse = "collapse";

        const headers = [
            "Data ID",
            "Data Type",
            "Access Count",
            "Classification"
        ];

        const headerRow = document.createElement("tr");

        headers.forEach(header => {
            const th = document.createElement("th");
            th.textContent = header;
            th.style.textAlign = "left";
            th.style.padding = "12px";
            th.style.borderBottom = "1px solid #334155";
            headerRow.appendChild(th);
        });

        table.appendChild(headerRow);

        records.forEach(record => {
            const row = document.createElement("tr");

            const values = [
                record.data_id,
                record.data_type,
                record.access_count,
                record.memory_classification
            ];

            values.forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value ?? "--";
                cell.style.padding = "12px";
                cell.style.borderBottom = "1px solid #263449";
                row.appendChild(cell);
            });

            table.appendChild(row);
        });

        classificationRecords.replaceChildren(table);

    } catch (error) {
        classificationRecords.textContent =
            "Unable to load classifications: " + error.message;
    }
}

// ==========================================
// MEMORY MONITORING
// ==========================================

async function loadMemoryMonitor() {
    try {
        const data = await apiRequest("/memory-snapshot", {
            method: "POST"
        });

        const usage = Number(data.ram_usage_percentage);

        ramUsageElement.textContent =
            Number.isFinite(usage) ? `${usage}%` : "--";

        monitorDetails.textContent =
            "LIVE MEMORY SNAPSHOT\n\n" +
            JSON.stringify(data, null, 2);

    } catch (error) {
        monitorDetails.textContent =
            "Memory monitoring error: " + error.message;
    }
}

// ==========================================
// REFRESH DASHBOARD
// ==========================================

async function refreshDashboard() {
    await Promise.allSettled([
        loadAllRecords(),
        loadClassifications(),
        loadMemoryMonitor()
    ]);
}

// Refresh button

document.getElementById("refresh-monitor")
    .addEventListener("click", async () => {
        const button = document.getElementById("refresh-monitor");

        button.disabled = true;
        button.textContent = "Refreshing...";

        await refreshDashboard();

        button.disabled = false;
        button.textContent = "Refresh";
    });

// ==========================================
// INITIALIZE SOMR
// ==========================================

async function initializeSOMR() {
    await checkBackend();
    await refreshDashboard();
}

// Start application

initializeSOMR();

// Periodic dashboard refresh
setInterval(() => {
    checkBackend();
    refreshDashboard();
}, 15000);
