let logs = [];
let lastKeyTime = null;
let lastMouseLogTime = 0;
let tabHiddenTime = null;

function logEvent(type, data = {}) {
    logs.push({
        event: type,
        time: Date.now(),
        ...data
    });
}

/* ---------------- KEYBOARD BEHAVIOR ---------------- */

document.addEventListener("keydown", (e) => {
    let now = Date.now();

    if (lastKeyTime !== null) {
        logEvent("key_interval", { interval: now - lastKeyTime });
    }

    lastKeyTime = now;
    logEvent("keydown", { key: e.key });
});

/* ---------------- MOUSE BEHAVIOR (THROTTLED) ---------------- */

document.addEventListener("mousemove", () => {
    let now = Date.now();
    if (now - lastMouseLogTime > 200) { // log once every 200ms
        logEvent("mouse_move");
        lastMouseLogTime = now;
    }
});

/* ---------------- COPY / PASTE BEHAVIOR ---------------- */

document.addEventListener("copy", () => {
    logEvent("copy");
});

document.addEventListener("paste", (e) => {
    let pastedText = (e.clipboardData || window.clipboardData).getData("text");
    logEvent("paste", { length: pastedText.length });
});

/* ---------------- TAB SWITCHING ---------------- */

document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
        tabHiddenTime = Date.now();
        logEvent("tab_switch");
    } else if (tabHiddenTime !== null) {
        let duration = Date.now() - tabHiddenTime;
        logEvent("tab_return", { duration });
        tabHiddenTime = null;
    }
});

/* ---------------- SEND LOGS ---------------- */

setInterval(() => {
    if (logs.length === 0) return;

    fetch("http://127.0.0.1:5000/log_event", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(logs)
    })
    .then(response => response.json())   // 🔥 THIS WAS MISSING
    .then(data => {
        console.log("Risk received:", data);

        document.getElementById("riskScore").innerText =
            `Risk Score: ${data.risk_score} (${data.risk_score > 50 ? "Suspicious" : "Normal"})`;
    })
    .catch(err => console.error("EduShield error:", err));

    logs = [];
}, 60000);
