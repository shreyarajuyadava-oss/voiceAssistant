// CLOCK
function updateClock() {
    const n = new Date();
    document.getElementById("timeValue").innerText = n.toLocaleTimeString();
    document.getElementById("dateValue").innerText = n.toDateString();
}
setInterval(updateClock, 1000);
updateClock();

// ELEMENTS
const userInput = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const listenBtn = document.getElementById("listenBtn");
const stopBtn = document.getElementById("stopBtn");
const statusText = document.getElementById("statusText");
const coreImage = document.getElementById("coreImage");
const langSelect = document.getElementById("langSelect");

// =======================
// FAST TEXT SEND
// =======================
sendBtn.onclick = sendText;
userInput.onkeydown = e => e.key === "Enter" && sendText();

async function sendText() {
    const text = userInput.value.trim();
    if (!text) return;

    statusText.innerText = "Thinking...";
    
    // do NOT wait for TTS → faster
    const res = await fetch("/voiceText", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text })
    });

    const data = await res.json();
    statusText.innerText = "Assistant: " + data.message;

    // preload the audio very fast
    playAudioFast();
}

// FAST AUDIO PLAYER
function playAudioFast() {
    setTimeout(() => {
        const a = new Audio("/audio?" + Date.now());
        a.play().catch(err => console.log(""));
    }, 150); // small delay so backend finishes writing file
}


// =======================
// VOICE CONTROL
// =======================

let mediaRecorder;
let chunks = [];

listenBtn.onclick = startListening;
stopBtn.onclick = stopListening;

async function startListening() {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

    chunks = [];
    mediaRecorder = new MediaRecorder(stream, { mimeType: "audio/webm" });
    mediaRecorder.ondataavailable = e => chunks.push(e.data);
    mediaRecorder.onstop = sendVoice;

    mediaRecorder.start();
    coreImage.classList.add("listening");
    statusText.innerText = "Listening...";
}

function stopListening() {
    if (mediaRecorder) {
        mediaRecorder.stop();
        coreImage.classList.remove("listening");
        statusText.innerText = "Processing...";
    }
}

// =======================
// FAST VOICE SEND
// =======================
async function sendVoice() {
    const blob = new Blob(chunks, { type: "audio/webm" });

    statusText.innerText = "Thinking...";

    const res = await fetch("/voice", {
        method: "POST",
        body: blob
    });

    const data = await res.json();
    statusText.innerText = "Assistant: " + data.message;

    playAudioFast();
}
