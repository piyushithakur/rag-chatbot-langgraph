const chatForm = document.getElementById("chat-form");
const messageInput = document.getElementById("message");
const chatBox = document.getElementById("chat-box");

chatForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const message = messageInput.value.trim();

    if (!message) {
        return;
    }

    // Display user's question
    chatBox.innerHTML += `<p><b>You:</b> ${message}</p>`;

    messageInput.value = "";

    try {
        // Send question to FastAPI
        const response = await fetch("http://127.0.0.1:8000/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message
            })
        });

        const data = await response.json();

        // Display chatbot answer
        chatBox.innerHTML += `<p><b>Chatbot:</b> ${data.response}</p>`;

    } catch (error) {
        chatBox.innerHTML += `<p><b>Error:</b> Could not connect to the backend.</p>`;
        console.error(error);
    }
});
