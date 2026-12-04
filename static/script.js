
const chatBox = document.getElementById("chat-box");
const userInput = document.getElementById("user-input");
const chatForm = document.getElementById("chat-form");
const sendButton = document.getElementById("send-btn");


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
    bubble.textContent = message;

    row.appendChild(avatar);
    row.appendChild(bubble);

    chatBox.appendChild(row);

    if (isBot && source) {
        const sourceElement = document.createElement("div");

        sourceElement.classList.add("message-source");
        sourceElement.textContent = "Source: " + source;

        chatBox.appendChild(sourceElement);
    }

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
