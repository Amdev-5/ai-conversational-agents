# Interview Practice Partner

An AI-powered conversational agent that conducts mock interviews across multiple roles and provides detailed performance feedback. Built with Python FastAPI backend and vanilla JavaScript frontend, leveraging Google's Gemini AI.

![Interview Practice Partner](https://img.shields.io/badge/AI-Gemini%202.0-blue)
![Python](https://img.shields.io/badge/Python-3.8%2B-green)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104-teal)
![License](https://img.shields.io/badge/License-MIT-yellow)

## Features

- **6 Interview Roles**: Software Engineer, Sales Representative, Product Manager, Data Scientist, Retail Associate, Marketing Manager
- **Dynamic Questions**: AI generates relevant, role-specific questions
- **Intelligent Follow-ups**: Questions adapt based on candidate responses
- **Comprehensive Feedback**: Detailed performance analysis with ratings
- **Dual Mode Support**:
  - Chat Mode (text-based)
  - Voice Mode (speech-to-text and text-to-speech)
- **Interview Transcript**: Complete Q&A history
- **Performance Metrics**: Ratings for overall performance, communication, and technical knowledge
- **Modern UI**: Clean, intuitive interface

## Tech Stack

### Backend
- **Python 3.8+**
- **FastAPI** - Modern async web framework
- **Google Gemini AI** (gemini-2.0-flash-lite-001)
- **Uvicorn** - ASGI server
- **Pydantic** - Data validation

### Frontend
- **HTML5/CSS3**
- **Vanilla JavaScript** - No frameworks
- **Web Speech API** - For voice features
- **Fetch API** - For backend communication

## Architecture

```
┌─────────────────────────────────┐
│     Frontend (Browser)          │
│  • HTML/CSS/JavaScript          │
│  • Voice Recognition            │
│  • Speech Synthesis             │
└──────────────┬──────────────────┘
               │ REST API
┌──────────────▼──────────────────┐
│     Backend (FastAPI)           │
│  • API Endpoints                │
│  • Session Management           │
│  • Interview Templates          │
└──────────────┬──────────────────┘
               │ API Calls
┌──────────────▼──────────────────┐
│     Google Gemini AI            │
│  • Question Generation          │
│  • Response Evaluation          │
│  • Feedback Generation          │
└─────────────────────────────────┘
```

## Installation

### Prerequisites
- Python 3.8 or higher
- Google Gemini API key ([Get one here](https://aistudio.google.com/api_key))
- Modern web browser (Chrome/Edge recommended for voice features)

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/interview-practice-partner.git
   cd interview-practice-partner
   ```

2. **Install dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   # Create .env file in backend directory
   echo "GOOGLE_API_KEY=your_api_key_here" > .env
   ```

4. **Start the backend server**
   ```bash
   python serve_frontend.py
   ```
   Server will start on `http://localhost:8001`

5. **Access the application**
   - Open your browser to `http://localhost:8001`
   - Or open `frontend/templates/index.html` directly

## Usage

### Starting an Interview

1. Select an interview role from the dropdown
2. Enter your name (optional)
3. Click "Start Interview"
4. Answer questions one by one
5. Click "End Interview" when ready or after 3-5 questions

### Chat Mode

- Type your answers in the input field
- Click "Send" or press Enter
- AI asks follow-up questions based on your responses

### Voice Mode (Chrome/Edge)

1. Click "Voice Mode" button
2. Click the microphone icon 🎤
3. Speak your answer
4. The AI will respond with text and speech

### Getting Feedback

After ending the interview, you'll receive:
- Overall Performance rating (1-10)
- Strengths identified
- Areas for improvement
- Communication Skills rating
- Technical Knowledge rating
- Specific recommendations

## Available Interview Roles

1. **Software Engineer**
   - Technical questions
   - Problem-solving scenarios
   - System design discussions
   - Coding approach questions

2. **Sales Representative**
   - Sales strategy questions
   - Client handling scenarios
   - Negotiation skills
   - Closing techniques

3. **Product Manager**
   - Product strategy questions
   - Stakeholder management
   - Feature prioritization
   - User research approach

4. **Data Scientist**
   - Statistical concepts
   - Machine learning techniques
   - Data analysis scenarios
   - Model evaluation methods

5. **Retail Associate**
   - Customer service scenarios
   - Problem-solving skills
   - Sales techniques
   - Team collaboration

6. **Marketing Manager**
   - Campaign strategy
   - Brand management
   - Analytics and metrics
   - Creative thinking

## API Documentation

Once the server is running, access the interactive API documentation at:
- Swagger UI: `http://localhost:8001/docs`
- ReDoc: `http://localhost:8001/redoc`

### Key Endpoints

- `POST /api/interview/start` - Begin interview session
- `POST /api/interview/answer` - Submit answer and get next question
- `POST /api/interview/end` - Conclude interview and get feedback
- `GET /api/interview/status/{session_id}` - Get interview progress

## Project Structure

```
interview-practice-partner/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── serve_frontend.py    # Server with static file serving
│   ├── requirements.txt     # Python dependencies
│   └── .env                 # Environment variables (not in repo)
├── frontend/
│   ├── templates/
│   │   └── index.html       # Main UI
│   └── static/
│       └── app.js           # JavaScript logic
└── README.md
```

## Development

### Running in Development Mode

```bash
cd backend
uvicorn main:app --reload --port 8001
```

### Adding New Interview Roles

Edit `backend/main.py` and add to `INTERVIEW_TEMPLATES`:

```python
INTERVIEW_TEMPLATES = {
    "your_role": {
        "id": "your_role",
        "title": "Your Role Title",
        "icon": "🎯",
        "description": "Description of the role",
        "questions": [
            "Sample question 1",
            "Sample question 2",
            # Add more questions
        ]
    }
}
```

### Browser Compatibility

**Full Support (including voice):**
- Google Chrome ✅
- Microsoft Edge ✅
- Opera ✅

**Limited Support (chat only):**
- Safari ⚠️
- Firefox ⚠️

## Environment Variables

Create a `.env` file in the `backend/` directory:

```env
GOOGLE_API_KEY=your_google_gemini_api_key
```

## Features in Detail

### Feedback Analysis

Each feedback report includes:

1. **Overall Performance**: Numerical rating and summary
2. **Strengths**: 3-5 specific positive points
3. **Areas for Improvement**: Constructive feedback with actionable suggestions
4. **Communication Skills**: Assessment of clarity and articulation
5. **Technical Knowledge**: Role-specific expertise evaluation
6. **Recommendations**: Specific advice for interview preparation

### AI Capabilities

- Context-aware question generation
- Adaptive difficulty based on responses
- Natural conversation flow
- Constructive, professional feedback
- Personalized recommendations
- Interview best practices

## Troubleshooting

### Backend won't start
- Check Python version: `python --version` (needs 3.8+)
- Verify API key in `.env` file
- Check dependencies are installed
- Make sure port 8001 is available

### Voice features not working
- Use Chrome or Microsoft Edge
- Grant microphone permissions
- Check browser console for errors
- Alternative: Use Chat Mode

### Interview not progressing
- Check console for errors
- Verify backend is running
- Refresh the page and start new session

### API errors
- Verify API key is valid
- Check internet connection
- Review API quotas at [Google AI Studio](https://aistudio.google.com)

## Best Practices

### For Best Interview Practice

1. **Prepare Your Environment**: Quiet space, good internet connection
2. **Answer Thoughtfully**: Take time to formulate complete responses
3. **Be Specific**: Provide concrete examples and details
4. **Stay Professional**: Treat it like a real interview
5. **Review Feedback**: Carefully read the feedback and recommendations
6. **Practice Regularly**: Multiple sessions improve interview skills

## License

MIT License - feel free to use this project for learning and portfolio purposes.

## Acknowledgments

- Built with [Google Gemini AI](https://ai.google.dev/)
- Powered by [FastAPI](https://fastapi.tiangolo.com/)
- Uses [Web Speech API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API)

---

**Note**: This project requires a Google Gemini API key. Get your free key at [Google AI Studio](https://aistudio.google.com/api_key).
