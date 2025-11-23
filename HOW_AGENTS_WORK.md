# How AI Conversational Agents Work
## Complete Technical Guide

This document explains the internal workings of both AI conversational agents, their architecture, code flow, and how all components work together.

---

## Table of Contents
1. [High-Level Architecture](#high-level-architecture)
2. [Technology Stack Deep Dive](#technology-stack-deep-dive)
3. [Backend Architecture](#backend-architecture)
4. [Frontend Architecture](#frontend-architecture)
5. [AI Integration](#ai-integration)
6. [Voice Features](#voice-features)
7. [Data Flow](#data-flow)
8. [Prompt Engineering](#prompt-engineering)
9. [Session Management](#session-management)
10. [Error Handling](#error-handling)

---

## High-Level Architecture

### Three-Layer Architecture

```
┌─────────────────────────────────────────────────┐
│              PRESENTATION LAYER                  │
│         (Frontend - HTML/CSS/JavaScript)         │
│                                                  │
│  • User Interface Components                    │
│  • Event Handlers                               │
│  • Voice Recognition (Browser API)              │
│  • Speech Synthesis (Browser API)               │
│  • State Management                             │
└──────────────────┬──────────────────────────────┘
                   │
                   │ HTTP/REST API
                   │ JSON payloads
                   │
┌──────────────────▼──────────────────────────────┐
│              APPLICATION LAYER                   │
│          (Backend - Python FastAPI)              │
│                                                  │
│  • API Endpoints (REST)                         │
│  • Request Validation (Pydantic)                │
│  • Business Logic                               │
│  • Session Management (In-Memory)               │
│  • Prompt Construction                          │
└──────────────────┬──────────────────────────────┘
                   │
                   │ API Calls
                   │ JSON requests/responses
                   │
┌──────────────────▼──────────────────────────────┐
│              AI SERVICE LAYER                    │
│         (Google Gemini API)                      │
│                                                  │
│  • Natural Language Processing                  │
│  • Context Understanding                        │
│  • Response Generation                          │
│  • Conversation Memory                          │
└─────────────────────────────────────────────────┘
```

### Why This Architecture?

1. **Separation of Concerns**: Each layer has a specific responsibility
2. **Maintainability**: Easy to update one layer without affecting others
3. **Testability**: Each layer can be tested independently
4. **Scalability**: Can scale backend and frontend separately
5. **Technology Independence**: Can swap technologies in each layer

---

## Technology Stack Deep Dive

### Backend: Python + FastAPI

**Why FastAPI?**
- **Async Support**: Native async/await for concurrent requests
- **Type Safety**: Built-in validation with Pydantic
- **Auto Documentation**: Automatic OpenAPI/Swagger docs
- **Performance**: One of the fastest Python frameworks
- **Modern**: Uses Python 3.8+ type hints

**Key Components:**

```python
# main.py structure
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import google.generativeai as genai
from dotenv import load_dotenv

# 1. Load environment variables
load_dotenv()

# 2. Create FastAPI app
app = FastAPI()

# 3. Configure CORS (allows frontend to call backend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production: specify exact origins
    allow_methods=["*"],
    allow_headers=["*"]
)

# 4. Configure AI model
genai.configure(api_key=os.environ.get("GOOGLE_API_KEY"))
model = genai.GenerativeModel('gemini-2.0-flash-lite-001')

# 5. Define API endpoints
@app.post("/api/chat")
async def chat(request: ChatRequest):
    # Handle chat logic
    pass
```

### Frontend: Vanilla JavaScript

**Why Vanilla JS (No Framework)?**
- **Simplicity**: No build tools, no complex setup
- **Learning**: Students understand core concepts
- **Lightweight**: Fast load times, minimal dependencies
- **Direct**: No abstraction layers to learn

**Key Components:**

```javascript
// app.js structure

// 1. Configuration
const API_BASE = 'http://localhost:8000';
let sessionId = generateSessionId();

// 2. Initialize features
initSpeechRecognition();

// 3. Event handlers
async function sendMessage() {
    // Make API call
    const response = await fetch(`${API_BASE}/api/chat`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({message, session_id})
    });

    // Update UI
    addMessage('assistant', data.response);
}

// 4. Voice integration
function toggleVoice() {
    recognition.start();
}
```

### AI: Google Gemini API

**Why Gemini?**
- **Free Tier**: Good for students learning
- **Fast**: Quick response times
- **Capable**: Handles complex conversations
- **Easy to Use**: Simple Python SDK

**Model Used**: `gemini-2.0-flash-lite-001`
- Optimized for speed
- Good quality responses
- Cost-effective

---

## Backend Architecture

### 1. Request Flow

```
User Input → Frontend → HTTP Request → FastAPI Endpoint
                                           ↓
                                    Validate Request (Pydantic)
                                           ↓
                                    Extract Session ID
                                           ↓
                                    Get/Create Session
                                           ↓
                                    Build AI Prompt
                                           ↓
                                    Call Gemini API
                                           ↓
                                    Process Response
                                           ↓
                                    Update Session
                                           ↓
                                    Return JSON Response
                                           ↓
                                    Frontend ← HTTP Response
```

### 2. Session Management

**In-Memory Storage:**

```python
# Global dictionary storing all sessions
sessions: Dict[str, Dict] = {}

# Session structure
{
    "session_123": {
        "conversation_history": [
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi there!"}
        ],
        "created_at": "2025-01-23T10:00:00",
        "last_activity": "2025-01-23T10:05:00",
        "metadata": {...}
    }
}
```

**Why In-Memory?**
- **Simple**: No database setup needed
- **Fast**: Instant access
- **Educational**: Easy to understand

**Trade-offs:**
- Data lost on restart (acceptable for demos)
- Doesn't scale to multiple servers
- No persistence

**Production Alternative**: Use Redis or PostgreSQL

### 3. API Endpoints

#### Company Research Assistant:

```python
# 1. Start Research
@app.post("/api/research/start")
async def start_research(request: ResearchRequest):
    """
    Initiates company research process

    Flow:
    1. Create session
    2. Search company information (using Gemini)
    3. Generate account plan (using Gemini)
    4. Store in session
    5. Return initial response
    """

# 2. Get Research Status
@app.get("/api/research/status/{session_id}")
async def get_status(session_id: str):
    """
    Returns current research progress

    Response:
    - progress: 0-100 percentage
    - status: 'in_progress' | 'completed'
    - updates: List of status messages
    - account_plan: Full plan text (when complete)
    """

# 3. Chat
@app.post("/api/chat")
async def chat(request: ChatRequest):
    """
    General chat about research

    Flow:
    1. Get session context
    2. Build prompt with history
    3. Call Gemini
    4. Update history
    5. Return response
    """
```

#### Interview Practice Partner:

```python
# 1. Start Interview
@app.post("/api/interview/start")
async def start_interview(request: InterviewRequest):
    """
    Begins interview session

    Flow:
    1. Get role template
    2. Initialize session
    3. Generate first question
    4. Return to user
    """

# 2. Submit Answer
@app.post("/api/interview/answer")
async def submit_answer(request: AnswerRequest):
    """
    Process user's answer

    Flow:
    1. Store answer in session
    2. Evaluate response quality
    3. Generate follow-up question
    4. Update session state
    5. Return next question
    """

# 3. End Interview
@app.post("/api/interview/end")
async def end_interview(request: EndRequest):
    """
    Conclude interview and generate feedback

    Flow:
    1. Retrieve all Q&A pairs
    2. Generate comprehensive feedback
    3. Calculate ratings
    4. Return detailed feedback
    """
```

### 4. Pydantic Models (Data Validation)

```python
from pydantic import BaseModel
from typing import Optional, List

class ChatRequest(BaseModel):
    """Validates incoming chat requests"""
    session_id: str
    message: str

    # Pydantic automatically:
    # - Checks types match
    # - Ensures required fields present
    # - Returns 422 error if invalid

class ResearchRequest(BaseModel):
    company_name: str
    session_id: str
    focus_areas: Optional[List[str]] = None
```

**Benefits:**
- Automatic validation
- Clear error messages
- Type safety
- Auto-generated API docs

---

## Frontend Architecture

### 1. File Structure

```
frontend/
├── templates/
│   └── index.html          # Main HTML structure
└── static/
    └── app.js              # All JavaScript logic
```

### 2. HTML Structure

**Key Sections:**

```html
<!-- 1. Header -->
<div class="header">
    <h1>App Title</h1>
    <div class="mode-toggle">
        <!-- Chat/Voice mode buttons -->
    </div>
</div>

<!-- 2. Main Content Area -->
<div class="content">
    <!-- Left sidebar: Forms/Controls -->
    <div class="sidebar">...</div>

    <!-- Right area: Chat/Results -->
    <div class="main-area">
        <!-- Messages display -->
        <div class="messages" id="messages"></div>

        <!-- Input area -->
        <div class="input-area">
            <input id="chatInput" />
            <button onclick="sendMessage()">Send</button>
        </div>
    </div>
</div>
```

### 3. JavaScript Architecture

**Module Pattern:**

```javascript
// Global state
let currentMode = 'chat';
let sessionId = generateSessionId();
let isRecording = false;
let recognition = null;

// Initialization
const voiceSupported = initSpeechRecognition();

// Event handlers
async function sendMessage() { ... }
function toggleVoice() { ... }
function addMessage(role, content) { ... }

// Utility functions
function generateSessionId() { ... }
function speakText(text) { ... }
```

### 4. API Communication

**Using Fetch API:**

```javascript
async function sendMessage() {
    const message = document.getElementById('chatInput').value;

    // 1. Make HTTP request
    const response = await fetch(`${API_BASE}/api/chat`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            session_id: sessionId,
            message: message
        })
    });

    // 2. Parse JSON response
    const data = await response.json();

    // 3. Update UI
    addMessage('assistant', data.response);
}
```

**Error Handling:**

```javascript
try {
    const response = await fetch(...);

    if (!response.ok) {
        throw new Error('API request failed');
    }

    const data = await response.json();
    // Success path

} catch (error) {
    console.error('Error:', error);
    addMessage('assistant', 'Sorry, something went wrong.');
}
```

---

## AI Integration

### 1. How Gemini API Works

**Request → Response Flow:**

```python
# 1. Configure API
import google.generativeai as genai
genai.configure(api_key="YOUR_API_KEY")

# 2. Create model instance
model = genai.GenerativeModel('gemini-2.0-flash-lite-001')

# 3. Generate response
response = model.generate_content("Your prompt here")

# 4. Extract text
text = response.text
```

### 2. Conversation History

**Maintaining Context:**

```python
# Build conversation history
history = []
for msg in session["conversation_history"]:
    history.append({
        "role": msg["role"],
        "parts": [msg["content"]]
    })

# Create chat with history
chat = model.start_chat(history=history)

# Send new message
response = chat.send_message(user_message)
```

### 3. Prompt Construction

**System Prompts (Role Definition):**

```python
# Company Research Assistant
system_prompt = """You are a professional business research assistant.
Your role is to:
- Research companies thoroughly
- Provide accurate, factual information
- Generate detailed account plans
- Answer follow-up questions about companies

Format responses clearly and professionally."""

# Interview Practice Partner
system_prompt = """You are an experienced interviewer for {role}.
Your role is to:
- Ask relevant, professional interview questions
- Evaluate candidate responses
- Provide constructive feedback
- Maintain a professional, encouraging tone

Ask one question at a time and wait for answers."""
```

**User Prompts (Task-Specific):**

```python
# Research prompt
prompt = f"""Research the company: {company_name}

Provide information on:
1. Company Overview
2. Products/Services
3. Market Position
4. Recent News
5. Key Competitors

Focus areas: {focus_areas if focus_areas else 'General overview'}
"""

# Interview question prompt
prompt = f"""As an interviewer for {role_title}, ask the next question.

Context:
- Candidate: {candidate_name}
- Previous questions: {previous_questions}
- Previous answers: {previous_answers}

Generate one relevant follow-up question based on their experience level and previous responses."""
```

### 4. Response Processing

```python
async def process_ai_response(raw_response):
    """
    Process and format AI response
    """
    # 1. Extract text
    text = raw_response.text

    # 2. Clean up formatting
    text = text.strip()

    # 3. Handle special cases
    if "```" in text:
        # Remove code fences if present
        text = text.replace("```", "")

    # 4. Validate response
    if not text or len(text) < 10:
        raise ValueError("Response too short")

    return text
```

---

## Voice Features

### 1. Speech Recognition (STT - Speech to Text)

**Using Web Speech API:**

```javascript
function initSpeechRecognition() {
    // Check browser support
    if ('webkitSpeechRecognition' in window) {
        recognition = new webkitSpeechRecognition();
    } else if ('SpeechRecognition' in window) {
        recognition = new SpeechRecognition();
    } else {
        // Not supported
        return false;
    }

    // Configure recognition
    recognition.continuous = false;      // Stop after one phrase
    recognition.interimResults = false;  // Only final results
    recognition.lang = 'en-US';         // Language

    // Handle results
    recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        document.getElementById('chatInput').value = transcript;
    };

    // Handle errors
    recognition.onerror = (event) => {
        console.error('Speech error:', event.error);
    };

    return true;
}

function startListening() {
    recognition.start();
}
```

**How It Works:**
1. Browser captures microphone input
2. Sends audio to browser's speech service
3. Returns text transcript
4. We populate the input field

**Browser Support:**
- Chrome/Edge: ✅ Full support
- Safari: ⚠️ Limited support
- Firefox: ❌ Requires configuration

### 2. Text-to-Speech (TTS)

**Using Speech Synthesis API:**

```javascript
function speakText(text) {
    // 1. Create utterance
    const utterance = new SpeechSynthesisUtterance(text);

    // 2. Configure voice settings
    utterance.rate = 1.0;     // Speed (0.1 to 10)
    utterance.pitch = 1.0;    // Pitch (0 to 2)
    utterance.volume = 1.0;   // Volume (0 to 1)
    utterance.lang = 'en-US'; // Language

    // 3. Speak
    speechSynthesis.speak(utterance);
}

// Stop speaking
function stopSpeaking() {
    speechSynthesis.cancel();
}
```

**How It Works:**
1. Browser's built-in TTS engine
2. Synthesizes speech from text
3. Plays through speakers
4. No server processing needed

**Browser Support:**
- All modern browsers: ✅ Works well

### 3. Voice Mode Flow

```
User clicks 🎤
    ↓
Start recording
    ↓
Capture speech (STT)
    ↓
Convert to text
    ↓
Populate input field
    ↓
User clicks Send (or auto-send)
    ↓
API processes message
    ↓
Receive response
    ↓
Speak response (TTS)
    ↓
Update UI
```

---

## Data Flow

### Company Research Assistant Flow

```
1. USER INITIATES RESEARCH
   ↓
   Frontend: User enters company name
   ↓
   Frontend: POST /api/research/start
   ↓
2. BACKEND PROCESSES
   ↓
   Create session ID
   ↓
   Call Gemini: "Research {company}"
   ↓
   Parse research results
   ↓
   Call Gemini: "Generate account plan based on: {research}"
   ↓
   Structure plan into 8 sections:
   - Executive Summary
   - Company Profile
   - Market Analysis
   - Products/Services
   - Competitive Landscape
   - SWOT Analysis
   - Engagement Strategy
   - Action Items
   ↓
   Store in session
   ↓
3. FRONTEND UPDATES
   ↓
   Poll /api/research/status/{session_id}
   ↓
   Update progress bar (0% → 100%)
   ↓
   Display status updates
   ↓
   When complete: Display account plan
   ↓
4. USER INTERACTION
   ↓
   User can chat about the research
   ↓
   Frontend: POST /api/chat
   ↓
   Backend: Uses session context + account plan
   ↓
   Gemini generates contextual response
   ↓
   Frontend: Display response
```

### Interview Practice Partner Flow

```
1. START INTERVIEW
   ↓
   User selects role (e.g., Software Engineer)
   ↓
   Frontend: POST /api/interview/start
   ↓
   Backend: Load role template
   ↓
   Gemini: Generate first question
   ↓
   Frontend: Display question
   ↓
2. ANSWER LOOP
   ↓
   User types/speaks answer
   ↓
   Frontend: POST /api/interview/answer
   ↓
   Backend: Store answer
   ↓
   Backend: Build context with Q&A history
   ↓
   Gemini: Evaluate answer + Generate follow-up
   ↓
   Frontend: Display next question
   ↓
   Repeat 3-5 times
   ↓
3. END INTERVIEW
   ↓
   User clicks "End Interview"
   ↓
   Frontend: POST /api/interview/end
   ↓
   Backend: Compile all Q&A pairs
   ↓
   Gemini: Generate comprehensive feedback
   ↓
   Parse feedback into sections:
   - Overall Performance
   - Strengths
   - Areas for Improvement
   - Communication Skills
   - Technical Knowledge
   - Specific Recommendations
   ↓
   Frontend: Display detailed feedback
```

---

## Prompt Engineering

### Principles Used

1. **Clear Role Definition**
   ```python
   "You are a professional business research assistant..."
   ```

2. **Specific Instructions**
   ```python
   "Provide information on:
   1. Company Overview
   2. Products/Services
   ..."
   ```

3. **Context Provision**
   ```python
   f"Previous conversation: {history}
   Current question: {user_question}"
   ```

4. **Format Specification**
   ```python
   "Format your response as:
   1. Section Name
   Content...

   2. Next Section
   Content..."
   ```

5. **Constraints**
   ```python
   "Keep response under 500 words"
   "Use professional tone"
   "Provide specific examples"
   ```

### Example Prompts

**Research Generation:**
```python
prompt = f"""Research {company_name} and create a comprehensive account plan.

Structure your response with these exact sections:

1. EXECUTIVE SUMMARY
Provide a high-level overview in 2-3 sentences.

2. COMPANY PROFILE
- Founded: Year
- Headquarters: Location
- Industry: Sector
- Size: Employee count and revenue

3. MARKET ANALYSIS
Analyze their market position, trends, and opportunities.

4. PRODUCTS/SERVICES
List and describe their main offerings.

5. COMPETITIVE LANDSCAPE
Identify top 3 competitors and differentiation.

6. SWOT ANALYSIS
Strengths:
Weaknesses:
Opportunities:
Threats:

7. ENGAGEMENT STRATEGY
Recommend approach for sales engagement.

8. ACTION ITEMS
List 3-5 specific next steps.

{f'Focus on: {focus_areas}' if focus_areas else ''}

Use factual information. If something is unknown, state it clearly."""
```

**Interview Feedback:**
```python
prompt = f"""You interviewed {candidate_name} for {role_title}.

Questions Asked:
{questions_list}

Candidate Answers:
{answers_list}

Provide detailed feedback in this format:

OVERALL PERFORMANCE: [Rating 1-10]
Brief summary of performance.

STRENGTHS:
- Point 1
- Point 2
- Point 3

AREAS FOR IMPROVEMENT:
- Point 1 with specific suggestion
- Point 2 with specific suggestion
- Point 3 with specific suggestion

COMMUNICATION SKILLS: [Rating 1-10]
Assessment of clarity, structure, and articulation.

TECHNICAL KNOWLEDGE: [Rating 1-10]
Assessment of domain expertise shown.

RECOMMENDATIONS:
Specific actionable advice for interview preparation.

Be constructive, professional, and encouraging."""
```

---

## Session Management

### Session Structure

```python
{
    "session_123": {
        # Core data
        "session_id": "session_123",
        "created_at": "2025-01-23T10:00:00",
        "last_activity": "2025-01-23T10:15:00",

        # Conversation
        "conversation_history": [
            {
                "role": "user",
                "content": "Research Google",
                "timestamp": "2025-01-23T10:00:01"
            },
            {
                "role": "assistant",
                "content": "Here's what I found...",
                "timestamp": "2025-01-23T10:00:05"
            }
        ],

        # Company Research specific
        "company_name": "Google",
        "research_status": "completed",
        "progress": 100,
        "account_plan": "...",
        "updates": [
            {"message": "Starting research...", "timestamp": "..."},
            {"message": "Analyzing market...", "timestamp": "..."}
        ],

        # Interview specific
        "interview_role": "software_engineer",
        "candidate_name": "John Doe",
        "questions": [...],
        "answers": [...],
        "current_question_index": 2
    }
}
```

### Session Lifecycle

```python
# 1. Create session
def create_session(session_id: str):
    sessions[session_id] = {
        "session_id": session_id,
        "created_at": datetime.now().isoformat(),
        "conversation_history": []
    }

# 2. Get session
def get_session(session_id: str):
    if session_id not in sessions:
        raise HTTPException(404, "Session not found")

    # Update last activity
    sessions[session_id]["last_activity"] = datetime.now().isoformat()

    return sessions[session_id]

# 3. Update session
def update_session(session_id: str, data: dict):
    session = get_session(session_id)
    session.update(data)

# 4. Delete session (cleanup)
def delete_old_sessions():
    """Delete sessions older than 24 hours"""
    now = datetime.now()
    to_delete = []

    for session_id, session in sessions.items():
        created = datetime.fromisoformat(session["created_at"])
        if (now - created).total_seconds() > 86400:  # 24 hours
            to_delete.append(session_id)

    for session_id in to_delete:
        del sessions[session_id]
```

---

## Error Handling

### Backend Error Handling

```python
from fastapi import HTTPException

# 1. Validation errors (automatic with Pydantic)
class ChatRequest(BaseModel):
    message: str
    session_id: str
    # FastAPI returns 422 if validation fails

# 2. Business logic errors
@app.post("/api/chat")
async def chat(request: ChatRequest):
    try:
        # Get session
        if request.session_id not in sessions:
            raise HTTPException(
                status_code=404,
                detail="Session not found"
            )

        # Call AI
        response = model.generate_content(request.message)

        if not response.text:
            raise HTTPException(
                status_code=500,
                detail="AI returned empty response"
            )

        return {"response": response.text}

    except HTTPException:
        raise  # Re-raise HTTP exceptions

    except Exception as e:
        # Log error
        print(f"Error in chat: {e}")

        # Return generic error
        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )

# 3. API key errors
if not os.environ.get("GOOGLE_API_KEY"):
    raise ValueError("GOOGLE_API_KEY not set in environment")
```

### Frontend Error Handling

```javascript
async function sendMessage() {
    try {
        // 1. Validate input
        const message = document.getElementById('chatInput').value.trim();
        if (!message) {
            alert('Please enter a message');
            return;
        }

        // 2. Make request
        const response = await fetch(`${API_BASE}/api/chat`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({message, session_id: sessionId})
        });

        // 3. Check response status
        if (!response.ok) {
            if (response.status === 404) {
                throw new Error('Session not found. Please refresh the page.');
            } else if (response.status === 500) {
                throw new Error('Server error. Please try again.');
            } else {
                throw new Error(`Error: ${response.status}`);
            }
        }

        // 4. Parse response
        const data = await response.json();

        if (!data.response) {
            throw new Error('Invalid response from server');
        }

        // 5. Update UI
        addMessage('assistant', data.response);

    } catch (error) {
        console.error('Error:', error);

        // Show user-friendly message
        addMessage('assistant',
            `Sorry, something went wrong: ${error.message}`
        );
    }
}
```

### Voice Error Handling

```javascript
function initSpeechRecognition() {
    if (!('webkitSpeechRecognition' in window)) {
        console.log('Speech recognition not supported');

        // Hide voice button
        const voiceBtn = document.getElementById('voiceBtn');
        if (voiceBtn) {
            voiceBtn.style.display = 'none';
        }

        return false;
    }

    recognition = new webkitSpeechRecognition();

    recognition.onerror = (event) => {
        console.error('Speech error:', event.error);

        let message = 'Voice recognition error. ';

        switch(event.error) {
            case 'no-speech':
                message += 'No speech detected. Try again.';
                break;
            case 'not-allowed':
                message += 'Microphone permission denied.';
                break;
            case 'network':
                message += 'Network error. Check connection.';
                break;
            default:
                message += 'Please try again.';
        }

        alert(message);
        stopRecording();
    };

    return true;
}
```

---

## Best Practices Implemented

### 1. Security
- API keys in environment variables (never in code)
- CORS configured properly
- Input validation with Pydantic
- Error messages don't expose internals

### 2. Performance
- Async/await for non-blocking I/O
- In-memory session storage for speed
- Efficient DOM updates
- Minimal API calls

### 3. User Experience
- Loading indicators
- Clear error messages
- Voice button auto-hides if unsupported
- Responsive design

### 4. Code Quality
- Type hints in Python
- Consistent naming conventions
- Clear function purposes
- Comments where needed
- Separation of concerns

### 5. Maintainability
- Modular structure
- Clear file organization
- Version tracking in code
- Documentation

---

## Common Patterns

### 1. Async Pattern (Backend)

```python
# Always use async for I/O operations
async def research_company(company_name: str):
    # Async AI call
    response = await call_gemini_async(company_name)

    # Async processing
    result = await process_results(response)

    return result
```

### 2. Promise Pattern (Frontend)

```javascript
// Chain promises for sequential operations
async function handleResearch() {
    const company = getCompanyName();

    // Start research
    await startResearch(company);

    // Poll for status
    const status = await pollStatus();

    // Display results
    displayResults(status);
}
```

### 3. Event-Driven Updates

```javascript
// Update UI based on events
recognition.onresult = (event) => {
    const text = event.results[0][0].transcript;
    updateInputField(text);
};

recognition.onerror = (event) => {
    handleVoiceError(event.error);
};
```

---

## Testing Approaches

### Manual Testing Checklist

**Backend:**
- [ ] Server starts without errors
- [ ] `/docs` endpoint accessible
- [ ] API returns valid responses
- [ ] Error handling works
- [ ] Session management works

**Frontend:**
- [ ] Page loads correctly
- [ ] Can send messages
- [ ] Messages display properly
- [ ] Voice button appears (Chrome/Edge)
- [ ] Error messages show

**Integration:**
- [ ] Full conversation flow
- [ ] Multiple sessions don't interfere
- [ ] Research completes successfully
- [ ] Interview flow works
- [ ] Voice mode functional

### API Testing (Using /docs)

```
1. Open http://localhost:8000/docs
2. Click on endpoint to test
3. Click "Try it out"
4. Enter test data
5. Click "Execute"
6. Verify response
```

---

## Deployment Considerations

### Current Setup (Development)
- Runs on localhost
- In-memory storage
- CORS allows all origins
- No authentication

### Production Recommendations
1. **Database**: Replace in-memory storage with PostgreSQL/Redis
2. **Authentication**: Add user authentication
3. **CORS**: Restrict to specific origins
4. **HTTPS**: Use SSL certificates
5. **Environment**: Use production API keys
6. **Logging**: Add proper logging
7. **Monitoring**: Add error tracking
8. **Rate Limiting**: Prevent abuse
9. **Scaling**: Use load balancer for multiple instances
10. **Caching**: Cache common requests

---

## Learning Path for Students

### Week 1: Understand the Flow
- Trace a single message from frontend to backend to AI
- Understand HTTP requests/responses
- Learn about JSON data format

### Week 2: Backend Basics
- Understand FastAPI routing
- Learn Pydantic validation
- Practice with API docs

### Week 3: AI Integration
- Understand prompt engineering
- Learn to call Gemini API
- Practice building conversation context

### Week 4: Frontend Development
- Build UI components
- Understand async JavaScript
- Learn Fetch API

### Week 5: Voice Features (Optional)
- Understand Web Speech API
- Implement STT and TTS
- Handle browser compatibility

### Week 6: Polish and Test
- Test all features
- Fix bugs
- Improve UX
- Create demo

---

## Troubleshooting Guide

### Issue: API not responding
**Solution:**
1. Check if backend is running
2. Check console for errors
3. Verify API_BASE URL is correct
4. Check CORS configuration

### Issue: Voice not working
**Solution:**
1. Use Chrome or Edge
2. Grant microphone permissions
3. Check console for errors
4. Fall back to chat mode

### Issue: Empty AI responses
**Solution:**
1. Check API key is valid
2. Verify model name is correct
3. Check prompt is well-formed
4. Review Gemini API limits

### Issue: Session not found
**Solution:**
1. Refresh page (creates new session)
2. Check backend hasn't restarted
3. Verify session_id is being sent

---

## Summary

Both AI conversational agents use a **three-layer architecture**:
1. **Frontend**: HTML/CSS/JavaScript for UI and user interaction
2. **Backend**: Python/FastAPI for business logic and API
3. **AI Service**: Google Gemini for natural language processing

Key technologies:
- **FastAPI**: Modern Python web framework
- **Pydantic**: Data validation
- **Google Gemini**: AI model
- **Web Speech API**: Browser-based voice features
- **Fetch API**: HTTP communication

The architecture is designed to be:
- **Simple**: Easy to understand and learn
- **Lightweight**: Minimal dependencies
- **Modular**: Clear separation of concerns
- **Educational**: Great for teaching full-stack development

Students learn:
- Full-stack development
- API design
- AI integration
- Async programming
- Voice technology
- Error handling
- Real-world application building

---

## Next Steps for Students

1. **Study this document** to understand how everything works
2. **Run the working demos** to see it in action
3. **Follow the STUDENT_LEARNING_GUIDE.md** to build your own version
4. **Experiment** with modifications and improvements
5. **Ask questions** when stuck
6. **Build incrementally** - one feature at a time
7. **Test frequently** - after each change
8. **Learn by doing** - the best way to truly understand!

Good luck building your AI agent!
