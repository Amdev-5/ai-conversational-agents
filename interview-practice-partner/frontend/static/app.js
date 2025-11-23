let currentMode = 'chat';
let sessionId = generateSessionId();
let selectedRole = null;
let isRecording = false;
let recognition = null;
let speechSynthesis = window.speechSynthesis;
let interviewStartTime = null;
let timerInterval = null;
let questionCount = 0;

const API_BASE = 'http://localhost:8001';

// Initialize speech recognition if available
function initSpeechRecognition() {
    if ('webkitSpeechRecognition' in window) {
        recognition = new webkitSpeechRecognition();
    } else if ('SpeechRecognition' in window) {
        recognition = new SpeechRecognition();
    } else {
        console.log('Speech recognition not supported in this browser');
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
        document.getElementById('answerInput').value = transcript;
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

const voiceSupported = initSpeechRecognition();

function generateSessionId() {
    return 'interview_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
}

function switchMode(mode) {
    currentMode = mode;

    // Update button states
    document.querySelectorAll('.mode-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    event.target.classList.add('active');
}

// Load available roles
async function loadRoles() {
    try {
        const response = await fetch(`${API_BASE}/api/roles`);
        const data = await response.json();

        const rolesGrid = document.getElementById('rolesGrid');
        rolesGrid.innerHTML = data.roles.map(role => `
            <div class="role-card" onclick="selectRole('${role.id}', '${role.title}')">
                <h3>${role.title}</h3>
                <p>${role.description}</p>
            </div>
        `).join('');

    } catch (error) {
        console.error('Error loading roles:', error);
    }
}

function selectRole(roleId, roleTitle) {
    selectedRole = { id: roleId, title: roleTitle };

    // Update UI
    document.querySelectorAll('.role-card').forEach(card => {
        card.classList.remove('selected');
    });
    event.currentTarget.classList.add('selected');
}

async function startInterview() {
    if (!selectedRole) {
        alert('Please select an interview role');
        return;
    }

    const candidateName = document.getElementById('candidateName').value.trim() || 'Candidate';

    try {
        const response = await fetch(`${API_BASE}/api/interview/start`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_id: sessionId,
                role: selectedRole.id,
                candidate_name: candidateName
            })
        });

        const data = await response.json();

        // Hide role selection, show interview area
        document.getElementById('roleSelection').classList.add('hidden');
        document.getElementById('interviewArea').classList.remove('hidden');

        // Update interview info
        document.getElementById('interviewRole').textContent = selectedRole.title + ' Interview';
        document.getElementById('candidateInfo').textContent = `Candidate: ${candidateName}`;
        document.getElementById('questionText').textContent = data.question;

        // Start timer
        interviewStartTime = Date.now();
        startTimer();

        questionCount = 1;
        updateQuestionCounter();

        // If in voice mode, speak the question
        if (currentMode === 'voice') {
            speakText(data.question);
        }

    } catch (error) {
        console.error('Error:', error);
        alert('Failed to start interview. Please try again.');
    }
}

async function submitAnswer() {
    const answer = document.getElementById('answerInput').value.trim();

    if (!answer) {
        alert('Please provide an answer');
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/api/interview/answer`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_id: sessionId,
                answer: answer
            })
        });

        const data = await response.json();

        // Clear answer input
        document.getElementById('answerInput').value = '';

        if (data.type === 'completed') {
            // Show feedback
            showFeedback(data.feedback);
        } else {
            // Update question
            document.getElementById('questionText').textContent = data.question;

            if (data.type === 'next_question') {
                questionCount = data.question_count;
                updateQuestionCounter();
            }

            // If in voice mode, speak the question
            if (currentMode === 'voice') {
                speakText(data.question);
            }
        }

    } catch (error) {
        console.error('Error:', error);
        alert('Failed to submit answer. Please try again.');
    }
}

async function endInterview() {
    if (!confirm('Are you sure you want to end the interview? You will receive feedback based on your answers so far.')) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/api/interview/end`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_id: sessionId
            })
        });

        const data = await response.json();
        showFeedback(data.feedback);

    } catch (error) {
        console.error('Error:', error);
        alert('Failed to end interview. Please try again.');
    }
}

async function showFeedback(feedbackText) {
    // Stop timer
    if (timerInterval) {
        clearInterval(timerInterval);
    }

    // Hide interview area, show feedback
    document.getElementById('interviewArea').classList.add('hidden');
    document.getElementById('feedbackArea').classList.remove('hidden');

    // Display feedback
    document.getElementById('feedbackContent').textContent = feedbackText;

    // Get and display transcript
    try {
        const response = await fetch(`${API_BASE}/api/interview/feedback/${sessionId}`);
        const data = await response.json();

        const transcriptDiv = document.getElementById('transcriptContent');
        const qaPairs = [];

        for (let i = 0; i < data.conversation.length; i += 2) {
            if (i + 1 < data.conversation.length) {
                qaPairs.push({
                    question: data.conversation[i].content,
                    answer: data.conversation[i + 1].content
                });
            }
        }

        transcriptDiv.innerHTML = qaPairs.map((qa, index) => `
            <div class="qa-pair">
                <div class="qa-question">Q${index + 1}: ${qa.question}</div>
                <div class="qa-answer">A: ${qa.answer}</div>
            </div>
        `).join('');

    } catch (error) {
        console.error('Error loading transcript:', error);
    }

    // If in voice mode, speak feedback summary
    if (currentMode === 'voice') {
        const summary = feedbackText.split('\n')[0];
        speakText('Interview complete. ' + summary);
    }
}

function updateQuestionCounter() {
    document.getElementById('questionCounter').textContent = `Question ${questionCount}/5`;
}

function startTimer() {
    timerInterval = setInterval(() => {
        const elapsed = Math.floor((Date.now() - interviewStartTime) / 1000);
        const minutes = Math.floor(elapsed / 60);
        const seconds = elapsed % 60;
        document.getElementById('timer').textContent = `Time: ${minutes}:${seconds.toString().padStart(2, '0')}`;
    }, 1000);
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
    utterance.rate = 0.95;
    utterance.pitch = 1.0;
    utterance.volume = 1.0;

    speechSynthesis.speak(utterance);
}

function resetInterview() {
    // Reset session
    sessionId = generateSessionId();
    selectedRole = null;
    questionCount = 0;
    interviewStartTime = null;

    // Reset UI
    document.getElementById('feedbackArea').classList.add('hidden');
    document.getElementById('roleSelection').classList.remove('hidden');
    document.getElementById('answerInput').value = '';
    document.getElementById('candidateName').value = '';

    // Reload roles
    loadRoles();
}

// Handle Enter key in answer textarea
document.addEventListener('DOMContentLoaded', () => {
    loadRoles();

    const answerInput = document.getElementById('answerInput');
    if (answerInput) {
        answerInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && e.ctrlKey) {
                submitAnswer();
            }
        });
    }
});

// Initial greeting in voice mode
if (currentMode === 'voice') {
    speakText('Welcome to the Interview Practice Partner. Please select a role to begin your practice interview.');
}
