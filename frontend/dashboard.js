const API_BASE = "http://127.0.0.1:5000";

let scoreChart;
let scoreData = [];
let timeLabels = [];
let tripInterval = null;
let harshCount = 0;
let overspeedCount = 0;
let accelCount = 0;

// LIVE CLOCK
setInterval(() => {
    const now = new Date();
    document.getElementById("liveTime").innerText =
        now.toLocaleTimeString();
}, 1000);

// START TRIP
async function startTrip() {
    await fetch(`${API_BASE}/start-trip`, { method: "POST" });

    document.getElementById("tripStatus").innerText = "Trip Status: Running";

    harshCount = 0;
    overspeedCount = 0;
    accelCount = 0;

    if (tripInterval) clearInterval(tripInterval);

    tripInterval = setInterval(fetchLiveData, 2000);
}

// STOP TRIP
async function stopTrip() {
    const res = await fetch(`${API_BASE}/stop-trip`, { method: "POST" });
    const summary = await res.json();

    console.log("Trip duration from backend:", summary.trip_duration_seconds);

    clearInterval(tripInterval);

    document.getElementById("tripStatus").innerText = "Trip Status: Stopped";
    document.getElementById("tripDuration").innerText =
        summary.trip_duration_seconds + " SEC";
    // Fill modal data
    document.getElementById("finalScore").innerText = summary.final_driver_score;
    document.getElementById("finalHarsh").innerText = summary.harsh_brakes;
    document.getElementById("finalOverspeed").innerText = summary.overspeed_count;
    document.getElementById("finalAccel").innerText = summary.rapid_accelerations;
    document.getElementById("finalDataPoints").innerText = summary.total_data_points;

    //  Show Predicted Issues
    const issuesContainer = document.getElementById("predictedIssues");
    issuesContainer.innerHTML = "";

    if (summary.predicted_issues.length === 0) {
        issuesContainer.innerHTML = "<p style='color:lightgreen;'>No major risks detected.</p>";
    } else {
        summary.predicted_issues.forEach(issue => {
            const div = document.createElement("div");

            let color = "orange";
            if (issue.severity === "HIGH") color = "red";
            if (issue.severity === "MEDIUM") color = "orange";

            div.innerHTML = `
            <p style="margin:8px 0;">
                ⚠ <strong>${issue.issue}</strong> – 
                ${issue.risk_percent}% 
                <span style="color:${color}; font-weight:bold;">
                    (${issue.severity})
                </span>
            </p>
        `;

            issuesContainer.appendChild(div);
        });
    }

    // Show modal
    document.getElementById("tripModal").style.display = "flex";
}

// FETCH LIVE DATA
async function fetchLiveData() {
    const res = await fetch(`${API_BASE}/live-data`);
    if (!res.ok) return;

    const data = await res.json();

    updateDashboard(data);
}

// UPDATE UI
function updateDashboard(data) {

    const sensor = data.sensor_data;

    document.getElementById("speed").innerText = sensor.speed;
    // Update Chart
    document.getElementById("score").innerText = data.driver_score;

    const currentTime = new Date().toLocaleTimeString();

    if (scoreData.length > 15) {
        scoreData.shift();
        timeLabels.shift();
    }

    scoreData.push(data.driver_score);
    timeLabels.push(currentTime);

    scoreChart.update();

    document.getElementById("rpm").innerText = sensor.rpm;
    document.getElementById("temp").innerText = sensor.engine_temp;

    // Fuel Bar
    document.getElementById("fuelBar").style.width =
        sensor.fuel_level + "%";
    document.getElementById("fuelText").innerText =
        Math.round(sensor.fuel_level) + "%";

    // Driver Score
    document.getElementById("score").innerText = data.driver_score;

    const circle = document.getElementById("scoreCircle");
    const circumference = 2 * Math.PI * 80;
    const offset =
        circumference - (data.driver_score / 100) * circumference;
    circle.style.strokeDashoffset = offset;

    // Driver Status
    const status = document.getElementById("driverStatus");
    if (data.driver_score > 80) {
        status.innerText = "SAFE";
        status.style.color = "#00ffcc";
    } else if (data.driver_score > 50) {
        status.innerText = "MODERATE";
        status.style.color = "orange";
    } else {
        status.innerText = "RISKY";
        status.style.color = "red";
    }

    // Risk Bar
    document.getElementById("riskBar").style.width =
        data.maintenance_risk_percent + "%";
    document.getElementById("riskText").innerText =
        data.maintenance_risk_percent + "%";

    // Alerts
    const container = document.getElementById("alertsContainer");
    container.innerHTML = "";

    if (data.alerts.length === 0) {
        container.innerHTML =
            "<div class='alert-item safe-alert'>No alerts</div>";
    } else {
        data.alerts.forEach(alert => {

            if (alert.includes("Overspeed")) overspeedCount++;
            if (alert.includes("Harsh")) harshCount++;
            if (alert.includes("Rapid")) accelCount++;

            const div = document.createElement("div");
            div.className = "alert-item";
            div.style.background = "rgba(255,0,0,0.3)";
            div.innerText = alert;
            container.appendChild(div);
        });
    }

    // Update Analytics
    document.getElementById("harshCount").innerText = harshCount;
    document.getElementById("overspeedCount").innerText = overspeedCount;
    document.getElementById("accelCount").innerText = accelCount;
}
function closeModal() {
    document.getElementById("tripModal").style.display = "none";
}
function initializeChart() {
    const ctx = document.getElementById("scoreChart").getContext("2d");

    scoreChart = new Chart(ctx, {
        type: "line",
        data: {
            labels: timeLabels,
            datasets: [{
                label: "Driver Score",
                data: scoreData,
                borderColor: "#00ffcc",
                backgroundColor: "rgba(0,255,204,0.2)",
                tension: 0.4,
                fill: true,
                pointRadius: 3
            }]
        },
        options: {
            responsive: true,
            scales: {
                x: {
                    ticks: { color: "#ffffff" }
                },
                y: {
                    ticks: { color: "#ffffff" },
                    min: 0,
                    max: 100
                }
            },
            plugins: {
                legend: {
                    labels: { color: "#ffffff" }
                }
            }
        }
    });
}
window.onload = function () {
    initializeChart();
};