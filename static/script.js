
const chatBox = document.getElementById("chat-box");
const userInput = document.getElementById("user-input");
const chatForm = document.getElementById("chat-form");
const sendButton = document.getElementById("send-btn");


function formatTime(date) {
    return date.toLocaleTimeString([], { hour: "numeric", minute: "2-digit" });
}

const welcomeTime = document.getElementById("welcome-time");
if (welcomeTime) {
    welcomeTime.textContent = formatTime(new Date());
}


function addMessage(message, className, source = null) {

    const row = document.createElement("div");
    row.classList.add("message-row");

    const isBot = className === "bot-message";

    row.classList.add(isBot ? "bot-row" : "user-row");

    const avatar = document.createElement("div");

    avatar.classList.add("message-avatar");

    if (isBot) {
        avatar.textContent = "🤖";
    } else {
        avatar.textContent = "👤";
        avatar.classList.add("user-avatar");
    }

    const bubble = document.createElement("div");

    bubble.classList.add("message", className);
    bubble.textContent = String(message ?? "").trim().replace(/[ \t]+\n/g, "\n").replace(/\n{3,}/g, "\n\n");

    const stack = document.createElement("div");
    stack.classList.add("message-stack");
    stack.appendChild(bubble);

    const meta = document.createElement("div");
    meta.classList.add("message-meta");

    const time = document.createElement("time");
    time.classList.add("message-time");
    time.textContent = formatTime(new Date());
    meta.appendChild(time);

    if (isBot && source) {
        const sourceElement = document.createElement("span");
        sourceElement.classList.add("message-source");
        sourceElement.textContent = "📄 " + source;
        sourceElement.title = "Source: " + source;
        meta.appendChild(sourceElement);
    }

    stack.appendChild(meta);

    row.appendChild(avatar);
    row.appendChild(stack);

    chatBox.appendChild(row);

    chatBox.scrollTop = chatBox.scrollHeight;
}


chatForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const message = userInput.value.trim();

    if (!message) return;

    addMessage(message, "user-message");

    userInput.value = "";
    sendButton.disabled = true;

    try {

        const response = await fetch("/chat", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })
        });

        if (!response.ok) {
            throw new Error("Server error");
        }

        const data = await response.json();

        addMessage(
            data.response,
            "bot-message",
            data.source
        );

    } catch (error) {

        console.error("Error:", error);

        addMessage(
            "Sorry, something went wrong. Please try again.",
            "bot-message"
        );

    } finally {

        sendButton.disabled = false;
        userInput.focus();

    }

});
