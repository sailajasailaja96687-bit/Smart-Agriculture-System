
const farmForm = document.getElementById("farmForm");
const analyzeBtn = document.getElementById("analyzeBtn");
const message = document.getElementById("message");

const results = document.getElementById("results");
const historyBody = document.getElementById("historyBody");


// Display text safely
function showText(id, value) {
    document.getElementById(id).textContent = value;
}


// Display list items safely
function showList(id, items, emptyMessage) {
    const list = document.getElementById(id);
    list.replaceChildren();

    const values = items.length ? items : [emptyMessage];

    values.forEach(item => {
        const li = document.createElement("li");
        li.textContent = item;
        list.appendChild(li);
    });
}


// Analyze farm
farmForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    message.textContent = "";
    analyzeBtn.disabled = true;
    analyzeBtn.textContent = "Analyzing...";

    const data = {
        temperature: document.getElementById("temperature").value,
        humidity: document.getElementById("humidity").value,
        moisture: document.getElementById("moisture").value
    };

    try {

        const response = await fetch("/api/analyze", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Analysis failed.");
        }

        // Display sensor readings
        showText("tempValue", result.temperature + " °C");
        showText("humidityValue", result.humidity + " %");
        showText("moistureValue", result.soil_moisture + " %");

        // Display individual status
        showText("tempStatus", result.temperature_status);
        showText("humidityStatus", result.humidity_status);
        showText("moistureStatus", result.moisture_status);

        // Display farm condition
        showText("farmStatus", result.farm_status);
        showText("cropHealth", result.crop_health);
        showText("irrigation", result.irrigation);

        // Display alerts and recommendations
        showList(
            "alerts",
            result.alerts,
            "No environmental alerts detected."
        );

        showList(
            "recommendations",
            result.recommendations,
            "Continue monitoring your farm."
        );

        results.hidden = false;

        results.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

        message.style.color = "#15803d";
        message.textContent = "Farm analysis completed and saved successfully!";

        // Refresh database history
        await loadHistory();

    } catch (error) {

        message.style.color = "#b91c1c";
        message.textContent = error.message;

    } finally {

        analyzeBtn.disabled = false;
        analyzeBtn.textContent = "🔍 Analyze Farm";

    }

});


// Load saved records from database
async function loadHistory() {

    historyBody.replaceChildren();

    try {

        const response = await fetch("/api/history");

        if (!response.ok) {
            throw new Error("Unable to load history.");
        }

        const records = await response.json();

        if (records.length === 0) {

            const row = document.createElement("tr");
            const cell = document.createElement("td");

            cell.colSpan = 7;
            cell.textContent = "No farm records available.";

            row.appendChild(cell);
            historyBody.appendChild(row);

            return;
        }

        records.forEach(record => {

            const row = document.createElement("tr");

            const values = [
                record.id,
                record.temperature + " °C",
                record.humidity + " %",
                record.soil_moisture + " %",
                record.farm_status,
                record.crop_health,
                record.created_at
            ];

            values.forEach(value => {

                const cell = document.createElement("td");
                cell.textContent = value;

                row.appendChild(cell);

            });

            historyBody.appendChild(row);

        });

    } catch (error) {

        const row = document.createElement("tr");
        const cell = document.createElement("td");

        cell.colSpan = 7;
        cell.textContent = error.message;

        row.appendChild(cell);
        historyBody.appendChild(row);

    }

}


// Refresh history button
document.getElementById("refreshHistory")
    .addEventListener("click", loadHistory);


// Load history when webpage opens
loadHistory();
