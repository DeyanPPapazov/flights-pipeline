document.addEventListener("DOMContentLoaded", () => {

    async function loadData() {
        const origin = document.getElementById("origin").value;
        const destination = document.getElementById("destination").value;
        const regulated = document.getElementById("regulated").checked;
        const violated = document.getElementById("violated").checked;
        const fls = document.getElementById("fls").checked;

        const params = new URLSearchParams({
            origin: origin,
            destination: destination,
            regulated: regulated,
            violated: violated,
            fls: fls
        });
    
        const response = await fetch("/api/filter?" + params.toString());
        const data = await response.json();

        renderTable(data.rows, data.columns);
    }

    function renderTable(rows, columns) {
        const head = document.getElementById("table-head");
        const body = document.getElementById("table-body");
        const count = document.getElementById("count");
        const flsCount = document.getElementById("fls-count");
        const regulatedCount = document.getElementById("regulated-count");
        const violationCountFromBG = document.getElementById("violation-count-fromBG");

        head.innerHTML = "";
        body.innerHTML = "";

        count.textContent = `Брой полети: ${rows.length}`;
        violationCountFromBG.textContent = `Брой нарушени полети от България: ${rows.filter(row => row["Нарушил"] === "Да" && row["ADEP"].startsWith("LB")).length}`;
        flsCount.textContent = `Брой FLS полети от България: ${rows.filter(row => row["MSG"] === "FLS" && row["ADEP"].startsWith("LB")).length}`;
        regulatedCount.textContent = `Брой регулирани полети: ${rows.filter(row => row["REGUL+"] !== null && row["REGUL+"] !== "").length}`;

        if (rows.length === 0) return;

        columns.forEach(col => {
            const th = document.createElement("th");
            th.textContent = col;
            head.appendChild(th);
        });

        rows.forEach(row => {
            const tr = document.createElement("tr");
            columns.forEach(col => {
                const td = document.createElement("td");
                td.textContent = row[col];
                tr.appendChild(td);
            });
            if(row["Нарушил"] === "Да") {
                tr.style.backgroundColor = "#f8d7da"; // Light red for violations
            }
            if(row["MSG"] === "FLS" && row["ADEP"].startsWith("LB")) {
                tr.style.fontWeight = "bold"; // Bold for FLS status
            }
            body.appendChild(tr);
        });
    }

    document.getElementById("origin").addEventListener("change", loadData);
    document.getElementById("regulated").addEventListener("change", loadData);
    document.getElementById("destination").addEventListener("change", loadData);
    document.getElementById("violated").addEventListener("change", loadData);
    document.getElementById("fls").addEventListener("change", loadData);

    loadData();
});