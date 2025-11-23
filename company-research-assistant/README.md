# Company Research Assistant

An AI-powered conversational agent that researches companies and generates comprehensive account plans. Built with Python FastAPI backend and vanilla JavaScript frontend, leveraging Google's Gemini AI.

![Company Research Assistant](https://img.shields.io/badge/AI-Gemini%202.0-blue)
![Python](https://img.shields.io/badge/Python-3.8%2B-green)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104-teal)
![License](https://img.shields.io/badge/License-MIT-yellow)

## Features

- **AI-Powered Research**: Automatically researches companies using Google Gemini AI
- **Account Plan Generation**: Creates detailed 8-section account plans including:
  - Executive Summary
  - Company Profile
  - Market Analysis
  - Products/Services
  - Competitive Landscape
  - SWOT Analysis
  - Engagement Strategy
  - Action Items
- **Interactive Chat**: Ask follow-up questions about the research
- **Dual Mode Support**:
  - Chat Mode (text-based)
  - Voice Mode (speech-to-text and text-to-speech)
- **Real-time Progress**: Track research progress with live updates
- **Modern UI**: Clean, responsive interface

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
│  • Prompt Engineering           │
└──────────────┬──────────────────┘
               │ API Calls
┌──────────────▼──────────────────┐
│     Google Gemini AI            │
│  • Natural Language Processing  │
│  • Research Generation          │
│  • Context Understanding        │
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
   git clone https://github.com/yourusername/company-research-assistant.git
   cd company-research-assistant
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
   Server will start on `http://localhost:8000`

5. **Access the application**
   - Open your browser to `http://localhost:8000`
   - Or open `frontend/templates/index.html` directly

## Usage

### Starting a Research

1. Enter a company name (e.g., "Google", "Microsoft", "Anthropic")
2. Optionally add focus areas (e.g., "AI, Cloud Computing")
3. Click "Start Research"
4. Watch the progress bar and updates
5. View the generated account plan

### Chat Mode

- Type questions in the input field
- Click "Send" or press Enter
- AI responds with contextual answers based on the research

### Voice Mode (Chrome/Edge)

1. Click "Voice Mode" button
2. Click the microphone icon 🎤
3. Speak your question
4. The AI will respond with text and speech

## API Documentation

Once the server is running, access the interactive API documentation at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Key Endpoints

- `POST /api/research/start` - Initiate company research
- `GET /api/research/status/{session_id}` - Get research progress
- `POST /api/chat` - Send chat messages

## Project Structure

```
company-research-assistant/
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
uvicorn main:app --reload --port 8000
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

### Account Plan Sections

Each generated account plan includes:

1. **Executive Summary**: High-level overview
2. **Company Profile**: Basic information (founded, HQ, industry, size)
3. **Market Analysis**: Market position, trends, opportunities
4. **Products/Services**: Main offerings and descriptions
5. **Competitive Landscape**: Top competitors and differentiation
6. **SWOT Analysis**: Strengths, Weaknesses, Opportunities, Threats
7. **Engagement Strategy**: Recommended sales approach
8. **Action Items**: Specific next steps

### AI Capabilities

- Factual company research
- Market intelligence
- Competitive analysis
- Strategic recommendations
- Follow-up Q&A
- Context-aware conversations

## Troubleshooting

### Backend won't start
- Check Python version: `python --version` (needs 3.8+)
- Verify API key in `.env` file
- Check dependencies are installed

### Voice features not working
- Use Chrome or Microsoft Edge
- Grant microphone permissions
- Check browser console for errors
- Alternative: Use Chat Mode

### API errors
- Verify API key is valid
- Check internet connection
- Review API quotas at [Google AI Studio](https://aistudio.google.com)

## License

MIT License - feel free to use this project for learning and portfolio purposes.

## Acknowledgments

- Built with [Google Gemini AI](https://ai.google.dev/)
- Powered by [FastAPI](https://fastapi.tiangolo.com/)
- Uses [Web Speech API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API)

---

**Note**: This project requires a Google Gemini API key. Get your free key at [Google AI Studio](https://aistudio.google.com/api_key).
