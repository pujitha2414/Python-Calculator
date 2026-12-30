const display = document.getElementById("display");

// Add numbers and operators
function appendValue(value) {
    if (value === "×") {
        display.value += "*";
    } 
    else if (value === "÷") {
        display.value += "/";
    } 
    else {
        display.value += value;
    }
}
// Clear display
function clearDisplay() {
    display.value = "";
}

// Delete last character
function deleteLast() {
    display.value = display.value.slice(0, -1);
}

// Calculate result
async function calculate() {
    try {
        const response = await fetch("/calculate", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                expression: display.value
            })
        });

        const data = await response.json();

        if (data.error) {
            display.value = data.error;
        } else {
            display.value = data.result;

            // Refresh calculation history
            loadHistory();
        }

    } catch (error) {
        display.value = "Error";
    }
}

// Load calculation history
async function loadHistory() {

    try {
        const response = await fetch("/history");

        const records = await response.json();

        const list = document.getElementById("history-list");

        list.innerHTML = "";

        records.forEach(record => {

            const item = document.createElement("li");

            item.textContent =
                record.expression + " = " + record.result;

            list.appendChild(item);

        });

    } catch (error) {
        console.log("Unable to load history");
    }
}

// Load history when page opens
loadHistory();
// Clear calculation history
async function clearHistory() {

    const response = await fetch("/clear-history", {
        method: "POST"
    });

    if (response.ok) {
        loadHistory();
    }
}
