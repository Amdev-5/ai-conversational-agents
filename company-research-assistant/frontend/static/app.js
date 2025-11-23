// Version 3 - Simplified (Edit Section Removed)
console.log('✅ Company Research Assistant v3 loaded - Simple & Working!');

let currentMode = 'chat';
let sessionId = generateSessionId();
let isRecording = false;
let recognition = null;
let speechSynthesis = window.speechSynthesis;
let currentSection = null;

const API_BASE = 'http://localhost:8000';

// Initialize speech recognition if available
function initSpeechRecognition() {
    if ('webkitSpeechRecognition' in window) {
        recognition = new webkitSpeechRecognition();
    } else if ('SpeechRecognition' in window) {
        recognition = new SpeechRecognition();
    } else {
        console.log('Speech recognition not supported in this browser');
        // Hide voice button if not supported
        const voiceBtn = document.getElementById('voiceBtn');
        if (voiceBtn) {
            voiceBtn.style.display = 'none';
        }
        return false;
    }

    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-US';

    recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        document.getElementById('chatInput').value = transcript;
        stopRecording();
    };

    recognition.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        alert('Voice recognition error: ' + event.error + '\n\nTry using Chrome or Edge for best voice support.');
        stopRecording();
    };

    recognition.onend = () => {
        stopRecording();
    };

    return true;
}

// Initialize on page load
const voiceSupported = initSpeechRecognition();

function generateSessionId() {
    return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
}

function switchMode(mode) {
    currentMode = mode;

    // Update button states
    document.querySelectorAll('.mode-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    event.target.classList.add('active');

    // Show appropriate interface
    if (mode === 'chat') {
        document.getElementById('chatInterface').classList.remove('hidden');
        document.getElementById('resultsInterface').classList.add('hidden');
    }
}

async function startResearch() {
    const companyName = document.getElementById('companyName').value.trim();
    if (!companyName) {
        alert('Please enter a company name');
        return;
    }

    const focusAreasInput = document.getElementById('focusAreas').value.trim();
    const focusAreas = focusAreasInput ? focusAreasInput.split(',').map(a => a.trim()) : null;

    // Show progress section
    document.getElementById('progressSection').classList.remove('hidden');
    document.getElementById('startResearchBtn').disabled = true;

    try {
        // Start polling for updates
        const pollInterval = setInterval(async () => {
            const status = await fetch(`${API_BASE}/api/research/status/${sessionId}`).then(r => r.json());

            // Update progress bar
            document.getElementById('progressFill').style.width = status.progress + '%';

            // Update updates list
            const updatesList = document.getElementById('updatesList');
            updatesList.innerHTML = status.updates.map(update =>
                `<div class="update-item">${update.message}</div>`
            ).join('');

            // Scroll to bottom
            updatesList.scrollTop = updatesList.scrollHeight;

            // If completed, show results
            if (status.status === 'completed') {
                clearInterval(pollInterval);
                document.getElementById('startResearchBtn').disabled = false;
                displayAccountPlan(status.account_plan);

                // Add to chat
                addMessage('assistant', 'Research complete! I\'ve generated a comprehensive account plan. You can view it by clicking the sections, or ask me to update specific parts.');
            }
        }, 1000);

        // Start the research
        const response = await fetch(`${API_BASE}/api/research/start`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                company_name: companyName,
                session_id: sessionId,
                focus_areas: focusAreas
            })
        });

        if (!response.ok) {
            throw new Error('Research failed');
        }

    } catch (error) {
        console.error('Error:', error);
        alert('Failed to start research. Please try again.');
        document.getElementById('startResearchBtn').disabled = false;
    }
}

function displayAccountPlan(planText) {
    const resultsArea = document.getElementById('accountPlan');

    // Parse the plan into sections
    const sections = planText.split(/\n(?=\d+\.\s+[A-Z])/);

    resultsArea.innerHTML = sections.map((section, index) => {
        const lines = section.trim().split('\n');
        const title = lines[0];
        const content = lines.slice(1).join('\n');

        return `
            <div class="plan-section">
                <h3>${title}</h3>
                <pre>${content}</pre>
            </div>
        `;
    }).join('');

    // Show results interface
    document.getElementById('resultsInterface').classList.remove('hidden');
}

function openEditModal(sectionName) {
    console.log('Opening edit modal for section:', sectionName);
    currentSection = sectionName;
    document.getElementById('sectionName').textContent = sectionName;
    document.getElementById('editInstructions').value = '';
    document.getElementById('editModal').classList.remove('hidden');
    console.log('currentSection set to:', currentSection);
}

function closeEditModal() {
    document.getElementById('editModal').classList.add('hidden');
    document.getElementById('editInstructions').value = '';
    currentSection = null;
}

// Close modal on Escape key
document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') {
        const modal = document.getElementById('editModal');
        if (modal && !modal.classList.contains('hidden')) {
            closeEditModal();
        }
    }
});

// Close modal when clicking outside
document.addEventListener('DOMContentLoaded', () => {
    const modal = document.getElementById('editModal');
    if (modal) {
        modal.addEventListener('click', (event) => {
            if (event.target === modal) {
                closeEditModal();
            }
        });
    }
});

async function updateSection() {
    const instructions = document.getElementById('editInstructions').value.trim();

    if (!currentSection) {
        alert('Error: No section selected. Please try again.');
        closeEditModal();
        return;
    }

    if (!instructions) {
        alert('Please provide update instructions');
        return;
    }

    try {
        const requestBody = {
            session_id: sessionId,
            section_name: currentSection,
            instructions: instructions
        };

        console.log('Updating section:', requestBody);

        const response = await fetch(`${API_BASE}/api/plan/update-section`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(requestBody)
        });

        const data = await response.json();

        if (data.status === 'success') {
            displayAccountPlan(data.updated_plan);
            closeEditModal();
            addMessage('assistant', `I've updated the ${currentSection} section as requested.`);
        } else if (data.detail) {
            console.error('API Error:', data.detail);
            alert('Error updating section. Please try again.');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to update section. Please try again.');
    }
}

async function sendMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();

    if (!message) return;

    // Add user message
    addMessage('user', message);
    input.value = '';

    try {
        const response = await fetch(`${API_BASE}/api/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_id: sessionId,
                message: message
            })
        });

        const data = await response.json();

        // Add assistant response
        addMessage('assistant', data.response);

        // If in voice mode, speak the response
        if (currentMode === 'voice') {
            speakText(data.response);
        }

    } catch (error) {
        console.error('Error:', error);
        addMessage('assistant', 'Sorry, I encountered an error. Please try again.');
    }
}

function addMessage(role, content) {
    const messagesDiv = document.getElementById('messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;
    messageDiv.innerHTML = `<div class="message-content">${content}</div>`;
    messagesDiv.appendChild(messageDiv);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

function handleKeyPress(event) {
    if (event.key === 'Enter') {
        sendMessage();
    }
}

function toggleVoice() {
    if (!recognition) {
        alert('Voice mode is not supported in your browser.\n\nPlease use one of these browsers:\n✅ Google Chrome (recommended)\n✅ Microsoft Edge\n✅ Opera\n\n❌ Safari (limited support)\n❌ Firefox (requires manual setup)');
        return;
    }

    if (isRecording) {
        recognition.stop();
    } else {
        try {
            recognition.start();
            startRecording();
        } catch (error) {
            console.error('Error starting recognition:', error);
            alert('Could not start voice recognition. Please check microphone permissions.');
        }
    }
}

function startRecording() {
    isRecording = true;
    document.getElementById('voiceBtn').classList.add('recording');
    document.getElementById('voiceBtn').textContent = '⏹️';
}

function stopRecording() {
    isRecording = false;
    document.getElementById('voiceBtn').classList.remove('recording');
    document.getElementById('voiceBtn').textContent = '🎤';
}

function speakText(text) {
    // Cancel any ongoing speech
    speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 1.0;
    utterance.pitch = 1.0;
    utterance.volume = 1.0;

    speechSynthesis.speak(utterance);
}

// Initial greeting in voice mode
if (currentMode === 'voice') {
    speakText('Hello! I am your Company Research Assistant. How can I help you today?');
}
