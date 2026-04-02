let editor = null;
let dbSchema = null; // { tableName: [col1, col2, ...], ... }

function initEditor() {
    const textarea = document.getElementById("sql-editor");
    if (!textarea) return;

    editor = CodeMirror.fromTextArea(textarea, {
        mode: "text/x-sql",
        theme: "monokai",
        lineNumbers: true,
        autofocus: true,
        indentWithTabs: false,
        tabSize: 2,
        hintOptions: { completeSingle: false },
        extraKeys: {
            "Ctrl-Enter": runQuery,
            "Cmd-Enter": runQuery,
            "Ctrl-Space": "autocomplete",
        },
    });

    // Auto-trigger autocomplete on letter/dot input
    editor.on("inputRead", function (cm, change) {
        if (change.origin !== "+input") return;
        const ch = change.text[0];
        if (/[a-zA-Z_.]/.test(ch)) {
            cm.showHint({ completeSingle: false });
        }
    });
}

function getSQL() {
    return editor ? editor.getValue().trim() : "";
}

function setSQL(sql) {
    if (editor) editor.setValue(sql);
}

async function runQuery() {
    const sql = getSQL();
    if (!sql) return;

    const runBtn = document.getElementById("run-btn");
    runBtn.ariaBusy = "true";

    try {
        const res = await fetch("/api/execute", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ sql }),
        });
        const data = await res.json();
        showResult(data);
    } catch (e) {
        showResult({ error: e.message });
    } finally {
        runBtn.ariaBusy = "false";
    }
}

async function submitAnswer(topicId, exerciseId) {
    const sql = getSQL();
    if (!sql) return;

    const submitBtn = document.getElementById("submit-btn");
    submitBtn.ariaBusy = "true";

    try {
        const res = await fetch(`/api/validate/${topicId}/${exerciseId}`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ sql }),
        });
        const data = await res.json();
        showValidationResult(data);
    } catch (e) {
        showResult({ error: e.message });
    } finally {
        submitBtn.ariaBusy = "false";
    }
}

async function showSolution(topicId, exerciseId) {
    try {
        const res = await fetch(`/api/solution/${topicId}/${exerciseId}`);
        const data = await res.json();
        setSQL(data.solution);
    } catch (e) {
        alert("Failed to load solution");
    }
}

async function resetDB() {
    try {
        await fetch("/api/reset", { method: "POST" });
        alert("Database reset to initial state!");
    } catch (e) {
        alert("Reset failed: " + e.message);
    }
}

async function loadSchema() {
    try {
        const res = await fetch("/api/schema");
        const tables = await res.json();

        // Build CodeMirror hint table: { tableName: [col1, col2, ...] }
        dbSchema = {};
        for (const t of tables) {
            dbSchema[t.name] = t.columns.map((c) => c.name);
        }
        if (editor) {
            editor.setOption("hintOptions", {
                completeSingle: false,
                tables: dbSchema,
            });
        }

        // Render schema sidebar if present
        const el = document.getElementById("schema-ref");
        if (!el) return;
        el.innerHTML = tables
            .map((t) => {
                const cols = t.columns
                    .map((c) => {
                        let badge = c.type;
                        if (c.pk) badge += " PK";
                        if (c.notnull) badge += " NOT NULL";
                        return `  <span class="schema-col">${escapeHtml(c.name)}</span> <span class="schema-type">${badge}</span>`;
                    })
                    .join("\n");
                return `<details open><summary><strong>${escapeHtml(t.name)}</strong></summary><pre class="schema-detail">${cols}</pre></details>`;
            })
            .join("");
    } catch (e) {
        const el = document.getElementById("schema-ref");
        if (el) el.textContent = "Failed to load schema";
    }
}

function showResult(data) {
    const section = document.getElementById("result-section");
    const status = document.getElementById("result-status");
    const tableWrapper = document.getElementById("result-table-wrapper");

    section.style.display = "block";

    if (data.error) {
        status.innerHTML = `<p class="result-error">${escapeHtml(data.error)}</p>`;
        tableWrapper.innerHTML = "";
        return;
    }

    if (data.affected !== undefined) {
        status.innerHTML = `<p>${data.affected} row(s) affected <small>(${data.time_ms}ms)</small></p>`;
        tableWrapper.innerHTML = "<p><em>DML executed in savepoint and rolled back. Data unchanged.</em></p>";
        return;
    }

    status.innerHTML = `<p>${data.rows.length} row(s) returned <small>(${data.time_ms}ms)</small></p>`;
    tableWrapper.innerHTML = buildTable(data.columns, data.rows);
}

function showValidationResult(data) {
    const section = document.getElementById("result-section");
    const status = document.getElementById("result-status");
    const tableWrapper = document.getElementById("result-table-wrapper");

    section.style.display = "block";

    if (data.error) {
        status.innerHTML = `<p class="result-error">${escapeHtml(data.error)}</p>`;
        tableWrapper.innerHTML = "";
        return;
    }

    if (data.correct) {
        status.innerHTML = `<p class="result-correct">&#10003; Correct! Well done.</p>`;
        tableWrapper.innerHTML = buildTable(data.actual_columns, data.actual_rows);
    } else {
        let msg = `<p class="result-incorrect">&#10007; Not quite right.</p>`;
        msg += `<p>Your query returned ${data.actual_row_count} row(s), expected ${data.expected_row_count}.</p>`;
        status.innerHTML = msg;

        let html = "<h4>Your Result</h4>" + buildTable(data.actual_columns, data.actual_rows);
        if (data.expected_columns && data.expected_rows) {
            html += "<h4>Expected Result</h4>" + buildTable(data.expected_columns, data.expected_rows);
        }
        tableWrapper.innerHTML = html;
    }
}

function buildTable(columns, rows) {
    if (!columns || columns.length === 0) return "<p><em>No columns</em></p>";
    if (rows.length === 0) return "<p><em>Empty result set</em></p>";

    let html = '<table role="grid"><thead><tr>';
    for (const col of columns) {
        html += `<th>${escapeHtml(col)}</th>`;
    }
    html += "</tr></thead><tbody>";
    for (const row of rows) {
        html += "<tr>";
        for (const val of row) {
            html += `<td>${val === null ? "<em>NULL</em>" : escapeHtml(String(val))}</td>`;
        }
        html += "</tr>";
    }
    html += "</tbody></table>";
    return html;
}

function escapeHtml(str) {
    const div = document.createElement("div");
    div.appendChild(document.createTextNode(str));
    return div.innerHTML;
}
