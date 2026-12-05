
document.addEventListener("DOMContentLoaded", function () {

    const aiButton = document.getElementById("aiAssistantButton");
    const aiPopup = document.getElementById("aiChatPopup");
    const closeButton = document.getElementById("closeAiChat");

    const chatMessages = document.getElementById("chatMessages");
    const chatInput = document.getElementById("chatInput");
    const sendButton = document.getElementById("sendMessageBtn");
    const languageSelect = document.getElementById("chatLanguage");

    const voiceButton = document.getElementById("voiceInputBtn");
    const voiceStatus = document.getElementById("voiceStatus");
    const speakToggle = document.getElementById("speakToggle");

    let voiceEnabled = true;

    // CHECK HTML ELEMENTS
    if (
        !aiButton || !aiPopup || !closeButton ||
        !chatMessages || !chatInput || !sendButton ||
        !languageSelect || !voiceButton ||
        !voiceStatus || !speakToggle
    ) {
        console.error("Chatbot HTML elements are missing.");
        return;
    }

    // OPEN CHAT
    aiButton.addEventListener("click", function () {
        aiPopup.classList.add("active");
        aiButton.style.display = "none";
        chatInput.focus();
    });

    // CLOSE CHAT
    closeButton.addEventListener("click", function () {
        aiPopup.classList.remove("active");
        aiButton.style.display = "flex";
    });

    // ADD MESSAGE
    function addMessage(message, sender) {

        const messageDiv = document.createElement("div");
        messageDiv.className = "message " + sender + "-message";

        if (sender === "bot") {
            const avatar = document.createElement("div");
            avatar.className = "message-avatar";
            avatar.textContent = "🌿";
            messageDiv.appendChild(avatar);
        }

        const content = document.createElement("div");
        content.className = "message-content";

        const paragraph = document.createElement("p");
        paragraph.textContent = message;

        content.appendChild(paragraph);
        messageDiv.appendChild(content);

        chatMessages.appendChild(messageDiv);

        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    // VOICE OUTPUT
    function speakMessage(message) {

        if (!voiceEnabled || !("speechSynthesis" in window)) {
            return;
        }

        window.speechSynthesis.cancel();

        const speech = new SpeechSynthesisUtterance(message);
        const language = languageSelect.value;

        if (language === "te") {
            speech.lang = "te-IN";
        } else if (language === "hi") {
            speech.lang = "hi-IN";
        } else {
            speech.lang = "en-IN";
        }

        speech.rate = 0.9;

        window.speechSynthesis.speak(speech);
    }

    // SEND MESSAGE
    async function sendMessage() {

        const message = chatInput.value.trim();

        if (!message) {
            voiceStatus.textContent = "Please enter your gardening question.";
            return;
        }

        if (sendButton.disabled) {
            return;
        }

        addMessage(message, "user");

        chatInput.value = "";

        const formData = new FormData();

        formData.append("message", message);
        formData.append("language", languageSelect.value);

        sendButton.disabled = true;

        voiceStatus.textContent = "Greenary AI is preparing a response...";

        const typing = document.createElement("div");

        typing.className = "typing-message";
        typing.textContent = "Greenary AI is typing...";

        chatMessages.appendChild(typing);

        chatMessages.scrollTop = chatMessages.scrollHeight;

        try {

            const response = await fetch("/chatbot/ask", {
                method: "POST",
                body: formData
            });

            const responseText = await response.text();

            console.log("Server Status:", response.status);
            console.log("Server Response:", responseText);

            let data;

            try {
                data = JSON.parse(responseText);
            } catch (error) {
                throw new Error(
                    "Invalid server response. HTTP Status: " + response.status
                );
            }

            typing.remove();

            if (response.ok && data.success) {

                addMessage(data.reply, "bot");

                speakMessage(data.reply);

                voiceStatus.textContent = "Ask another gardening question.";

            } else {

                addMessage(
                    data.reply || "Server error: " + response.status,
                    "bot"
                );

                voiceStatus.textContent = "Please try again.";
            }

        } catch (error) {

            typing.remove();

            console.error("Chatbot Connection Error:", error);

            addMessage(
                "Connection Error: " + error.message,
                "bot"
            );

            voiceStatus.textContent = "Connection error.";

        } finally {

            sendButton.disabled = false;

            chatInput.focus();
        }
    }

    // SEND BUTTON
    sendButton.addEventListener("click", sendMessage);

    // ENTER TO SEND
    chatInput.addEventListener("keydown", function (event) {

        if (event.key === "Enter" && !event.shiftKey) {

            event.preventDefault();

            sendMessage();
        }
    });

    // QUICK QUESTIONS
    document.querySelectorAll(".quick-btn").forEach(function (button) {

        button.addEventListener("click", function () {

            chatInput.value = button.dataset.question;

            sendMessage();
        });
    });

    // VOICE INPUT
    const SpeechRecognition =
        window.SpeechRecognition ||
        window.webkitSpeechRecognition;

    if (SpeechRecognition) {

        const recognition = new SpeechRecognition();

        recognition.continuous = false;
        recognition.interimResults = false;

        voiceButton.addEventListener("click", function () {

            const language = languageSelect.value;

            if (language === "te") {
                recognition.lang = "te-IN";
            } else if (language === "hi") {
                recognition.lang = "hi-IN";
            } else {
                recognition.lang = "en-IN";
            }

            voiceStatus.textContent = "Listening... Speak now.";

            try {
                recognition.start();
            } catch (error) {
                voiceStatus.textContent = "Voice input is already active.";
            }
        });

        recognition.onresult = function (event) {

            chatInput.value = event.results[0][0].transcript;

            voiceStatus.textContent = "Voice captured. Press send.";
        };

        recognition.onerror = function (event) {

            console.error("Voice Error:", event.error);

            voiceStatus.textContent = "Voice recognition failed. Try again.";
        };

        recognition.onend = function () {

            if (voiceStatus.textContent === "Listening... Speak now.") {
                voiceStatus.textContent = "Voice input stopped.";
            }
        };

    } else {

        voiceButton.disabled = true;

        voiceStatus.textContent =
            "Voice input is not supported in this browser.";
    }

    // VOICE ON / OFF
    speakToggle.addEventListener("click", function () {

        voiceEnabled = !voiceEnabled;

        if (voiceEnabled) {

            speakToggle.textContent = "🔊 Voice ON";

        } else {

            speakToggle.textContent = "🔇 Voice OFF";

            if ("speechSynthesis" in window) {
                window.speechSynthesis.cancel();
            }
        }
    });

});
