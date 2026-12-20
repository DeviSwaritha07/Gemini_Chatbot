
const chatBox = document.getElementById("chat-box");
const input = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");

let history = [];

function addMessage(text, type) {
    const message = document.createElement("div");
    message.className = "message " + type;
    message.textContent = text;

    chatBox.appendChild(message);
    chatBox.scrollTop = chatBox.scrollHeight;
}

async function sendMessage() {

    const message = input.value.trim();

    if (!message || sendBtn.disabled) return;

    addMessage(message, "user");

    input.value = "";
    sendBtn.disabled = true;

    const typing = document.createElement("div");
    typing.className = "message bot";
    typing.textContent = "Gemini is thinking...";
    chatBox.appendChild(typing);

    try {

        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message,
                history: history
            })
        });

        const data = await response.json();

        typing.remove();

        if (!response.ok) {
            addMessage(data.reply || "Something went wrong.", "bot");
            return;
        }

        addMessage(data.reply, "bot");

        history.push(
            { role: "user", text: message },
            { role: "model", text: data.reply }
        );

        history = history.slice(-10);

    } catch (error) {

        typing.remove();
        addMessage("Unable to connect. Please try again.", "bot");

    } finally {
        sendBtn.disabled = false;
        input.focus();
    }
}

function clearChat() {
    history = [];
    chatBox.innerHTML = "";
    addMessage("Chat cleared! What would you like to ask?", "bot");
}

input.addEventListener("keydown", function(event) {
    if (event.key === "Enter") {
        sendMessage();
    }
});
