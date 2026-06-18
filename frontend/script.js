let logs = [];

// ---- EVENTS ----
document.addEventListener("paste", (e) => {
    const text = e.clipboardData.getData("text");
    logs.push({
        event: "paste",
        length: text.length
    });
});

document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
        logs.push({ event: "tab_switch" });
    } else {
        logs.push({ event: "tab_return", duration: 5 });
    }
});

document.addEventListener("mousemove", () => {
    logs.push({ event: "mouse_move" });
});

// ---- SEND LOGS EVERY 60s ----
setInterval(() => {
    if (logs.length === 0) return;

    fetch("http://127.0.0.1:5000/log_event", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(logs)
    })
    .then(res => res.json())
    .then(data => {
        console.log("Risk score:", data.risk_score);
        document.getElementById("risk").innerText =
            `Risk Score: ${data.risk_score}`;
    });

    logs = [];
}, 60000);
