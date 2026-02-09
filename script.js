const chatMessages = document.getElementById('chat-messages');
const chatForm = document.getElementById('chat-form');
const userInput = document.getElementById('user-input');
const typingIndicator = document.getElementById('typing-indicator');
const voiceBtn = document.getElementById('voice-btn');
const clearBtn = document.getElementById('clear-btn');
const suggestions = document.querySelectorAll('.suggestion-chip');

const API_URL = 'http://127.0.0.1:5000/chat';

// Helper: Get Current Time
function getTime() {
    return new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

// Add Message to UI
function addMessage(text, isUser = false) {
    const messageDiv = document.createElement('div');
    messageDiv.classList.add('message');
    messageDiv.classList.add(isUser ? 'user' : 'bot');

    const bubble = document.createElement('div');
    bubble.classList.add('bubble');
    bubble.textContent = text;

    const timestamp = document.createElement('span');
    timestamp.classList.add('timestamp');
    timestamp.textContent = getTime();

    messageDiv.appendChild(bubble);
    messageDiv.appendChild(timestamp);

    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Show/Hide Typing
function showTyping() {
    typingIndicator.style.display = 'flex';
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function hideTyping() {
    typingIndicator.style.display = 'none';
}

// Handle Form Submission
async function handleSubmit(message) {
    if (!message) return;

    addMessage(message, true);
    userInput.value = '';
    showTyping();

    try {
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message }),
        });

        if (!response.ok) throw new Error('Network response was not ok');

        const data = await response.json();
        hideTyping();
        addMessage(data.response);
    } catch (error) {
        console.error('Fetch error:', error);
        hideTyping();
        addMessage("Oops! I'm having trouble connecting. Is the server running at http://127.0.0.1:5000?");
    }
}

chatForm.addEventListener('submit', (e) => {
    e.preventDefault();
    handleSubmit(userInput.value.trim());
});

// Suggestions
suggestions.forEach(chip => {
    chip.addEventListener('click', () => {
        handleSubmit(chip.textContent);
    });
});

// Clear Chat
clearBtn.addEventListener('click', () => {
    if (confirm('Clear all messages?')) {
        const welcome = chatMessages.firstElementChild;
        chatMessages.innerHTML = '';
        chatMessages.appendChild(welcome);
    }
});

// Voice Input (Web Speech API)
if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    const recognition = new Recognition();

    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-US'; // Default, will try to adapt

    voiceBtn.addEventListener('click', () => {
        recognition.start();
        voiceBtn.classList.add('listening');
    });

    recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        userInput.value = transcript;
        voiceBtn.classList.add('listening'); // keep highlighting for a sec
        setTimeout(() => {
            voiceBtn.classList.remove('listening');
            handleSubmit(transcript);
        }, 500);
    };

    recognition.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        voiceBtn.classList.remove('listening');
    };

    recognition.onend = () => {
        voiceBtn.classList.remove('listening');
    };
} else {
    voiceBtn.style.display = 'none';
}
