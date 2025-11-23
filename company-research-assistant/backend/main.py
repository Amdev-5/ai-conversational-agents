import os
import json
from datetime import datetime
from typing import Optional, Dict, List
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai
import asyncio
from collections import defaultdict
import httpx
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(title="Company Research Assistant")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Google Gemini client
genai.configure(api_key=os.environ.get("GOOGLE_API_KEY"))
model = genai.GenerativeModel('gemini-2.0-flash-lite-001')

# In-memory storage for sessions
research_sessions = defaultdict(dict)

class ResearchRequest(BaseModel):
    company_name: str
    session_id: str
    focus_areas: Optional[List[str]] = None

class UpdateSectionRequest(BaseModel):
    session_id: str
    section_name: str
    instructions: str

class ChatRequest(BaseModel):
    session_id: str
    message: str

# Simple web search function (using free approach)
async def search_company_info(company_name: str) -> Dict:
    """
    Simulates company research. In production, integrate with:
    - Serper API, SerpAPI, or Google Custom Search
    - Company databases like Crunchbase, PitchBook
    - News APIs
    """
    # For demo purposes, we'll use Gemini to generate plausible research
    # In production, replace this with actual API calls

    prompt = f"""You are a company research analyst. Provide comprehensive research about {company_name} in the following format:

Company Overview:
- Industry and sector
- Founded year and headquarters
- Company size and revenue (if public)
- Key products/services

Recent News & Developments:
- Recent news items (last 6 months)
- Product launches or updates
- Strategic partnerships

Market Position:
- Main competitors
- Market share insights
- Unique value propositions

Key Executives:
- CEO and leadership team
- Notable board members

Financial Highlights:
- Recent funding or financial performance
- Growth trajectory

Provide factual, well-researched information. If you're uncertain about specific details, indicate that."""

    response = model.generate_content(prompt)

    return {
        "research_data": response.text,
        "sources": ["Gemini Analysis", "Public Information"],
        "timestamp": datetime.now().isoformat()
    }

async def generate_account_plan(company_name: str, research_data: str, focus_areas: Optional[List[str]] = None) -> Dict:
    """Generate a comprehensive account plan using Gemini"""

    focus_context = ""
    if focus_areas:
        focus_context = f"\nFocus particularly on: {', '.join(focus_areas)}"

    prompt = f"""Based on the following research about {company_name}, create a comprehensive account plan.

Research Data:
{research_data}
{focus_context}

Generate an account plan with these sections:

1. EXECUTIVE SUMMARY
   - Brief overview and opportunity assessment

2. COMPANY PROFILE
   - Key details about the company
   - Business model and offerings

3. MARKET ANALYSIS
   - Industry trends
   - Competitive landscape
   - Market opportunities

4. STAKEHOLDER MAP
   - Key decision makers
   - Influence and engagement strategy

5. VALUE PROPOSITION
   - How our solutions align with their needs
   - Unique benefits we can provide

6. ENGAGEMENT STRATEGY
   - Recommended approach
   - Key milestones and timeline

7. RISK ASSESSMENT
   - Potential challenges
   - Mitigation strategies

8. SUCCESS METRICS
   - KPIs to track
   - Expected outcomes

Format each section clearly with headers and bullet points."""

    response = model.generate_content(prompt)

    return {
        "account_plan": response.text,
        "generated_at": datetime.now().isoformat()
    }

async def update_account_plan_section(original_plan: str, section_name: str, instructions: str) -> str:
    """Update a specific section of the account plan"""

    prompt = f"""You have the following account plan:

{original_plan}

The user wants to update the "{section_name}" section with these instructions:
{instructions}

Please provide the updated COMPLETE account plan with the modified section. Keep all other sections the same."""

    response = model.generate_content(prompt)
    return response.text

@app.post("/api/research/start")
async def start_research(request: ResearchRequest):
    """Start company research process"""
    try:
        session_id = request.session_id
        company_name = request.company_name

        # Initialize session
        research_sessions[session_id] = {
            "company_name": company_name,
            "status": "researching",
            "progress": 0,
            "updates": []
        }

        # Add initial update
        research_sessions[session_id]["updates"].append({
            "message": f"Starting research on {company_name}...",
            "timestamp": datetime.now().isoformat()
        })

        # Perform research
        research_sessions[session_id]["updates"].append({
            "message": "Gathering company information from multiple sources...",
            "timestamp": datetime.now().isoformat()
        })
        research_sessions[session_id]["progress"] = 30

        research_data = await search_company_info(company_name)

        research_sessions[session_id]["updates"].append({
            "message": "Analyzing market position and competitive landscape...",
            "timestamp": datetime.now().isoformat()
        })
        research_sessions[session_id]["progress"] = 60

        research_sessions[session_id]["research_data"] = research_data["research_data"]

        # Generate account plan
        research_sessions[session_id]["updates"].append({
            "message": "Generating account plan...",
            "timestamp": datetime.now().isoformat()
        })
        research_sessions[session_id]["progress"] = 80

        account_plan = await generate_account_plan(
            company_name,
            research_data["research_data"],
            request.focus_areas
        )

        research_sessions[session_id]["account_plan"] = account_plan["account_plan"]
        research_sessions[session_id]["status"] = "completed"
        research_sessions[session_id]["progress"] = 100
        research_sessions[session_id]["updates"].append({
            "message": "Research complete! Account plan generated.",
            "timestamp": datetime.now().isoformat()
        })

        return {
            "status": "success",
            "session_id": session_id,
            "account_plan": account_plan["account_plan"],
            "research_summary": research_data["research_data"]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/research/status/{session_id}")
async def get_research_status(session_id: str):
    """Get current research status and updates"""
    if session_id not in research_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    session = research_sessions[session_id]
    return {
        "status": session.get("status"),
        "progress": session.get("progress", 0),
        "updates": session.get("updates", []),
        "account_plan": session.get("account_plan"),
        "research_data": session.get("research_data")
    }

@app.post("/api/plan/update-section")
async def update_section(request: UpdateSectionRequest):
    """Update a specific section of the account plan"""
    try:
        session_id = request.session_id

        if session_id not in research_sessions:
            raise HTTPException(status_code=404, detail="Session not found")

        session = research_sessions[session_id]
        original_plan = session.get("account_plan")

        if not original_plan:
            raise HTTPException(status_code=400, detail="No account plan found for this session")

        updated_plan = await update_account_plan_section(
            original_plan,
            request.section_name,
            request.instructions
        )

        # Update the session
        research_sessions[session_id]["account_plan"] = updated_plan
        research_sessions[session_id]["updates"].append({
            "message": f"Updated section: {request.section_name}",
            "timestamp": datetime.now().isoformat()
        })

        return {
            "status": "success",
            "updated_plan": updated_plan
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat")
async def chat(request: ChatRequest):
    """Interactive chat with the research assistant"""
    try:
        session_id = request.session_id
        user_message = request.message

        # Get session context
        context = ""
        if session_id in research_sessions:
            session = research_sessions[session_id]
            if "research_data" in session:
                context = f"\n\nContext - Research on {session['company_name']}:\n{session['research_data'][:1000]}"

        prompt = f"""You are a helpful Company Research Assistant. You help users research companies and create account plans.

Be conversational and proactive. If you notice gaps in research or conflicting information, ask if the user wants you to investigate further.{context}

User: {user_message}
Assistant"""

        response = model.generate_content(prompt)

        return {
            "response": response.text
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/ws/chat/{session_id}")
async def websocket_chat(websocket: WebSocket, session_id: str):
    """WebSocket endpoint for real-time chat"""
    await websocket.accept()

    try:
        while True:
            data = await websocket.receive_text()
            message_data = json.loads(data)

            # Get session context
            context = ""
            if session_id in research_sessions:
                session = research_sessions[session_id]
                if "research_data" in session:
                    context = f"\n\nContext - Research on {session['company_name']}:\n{session['research_data'][:1000]}"

            prompt = f"""You are a helpful Company Research Assistant.{context}

User: {message_data["message"]}

Assistant"""

            response = model.generate_content(prompt)

            await websocket.send_json({
                "response": response.text,
                "timestamp": datetime.now().isoformat()
            })

    except WebSocketDisconnect:
        print(f"Client {session_id} disconnected")

@app.get("/")
async def root():
    return {"message": "Company Research Assistant API", "status": "running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
