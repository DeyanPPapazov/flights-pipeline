document.addEventListener("DOMContentLoaded", () => {

    async function loadData() {
        const origin = document.getElementById("origin").value;
        const regulated = document.getElementById("regulated").checked;

        const params = new URLSearchParams({
            origin: origin,
            regulated: regulated
        });
        
        const response = await fetch("/api/filter?" + params.toString());
        const data = await response.json();

        renderTable(data.rows, data.columns);
    }

    function renderTable(rows, columns) {
        const head = document.getElementById("table-head");
        const body = document.getElementById("table-body");
        const count = document.getElementById("count");
        const violationCount = document.getElementById("violation-count");
        


        head.innerHTML = "";
        body.innerHTML = "";

        count.textContent = `Брой полети: ${rows.length}`;
        const violations = rows.filter(row => row["Нарушил"] === "Да").length;

        violationCount.textContent = `Брой нарушени полети: ${violations}`;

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
            body.appendChild(tr);
        });
    }

    document.getElementById("origin").addEventListener("change", loadData);
    document.getElementById("regulated").addEventListener("change", loadData);

    loadData();
});