import os
import json
from datetime import datetime
from typing import Optional, List, Dict
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai
from collections import defaultdict
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(title="Interview Practice Partner")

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

# In-memory storage for interview sessions
interview_sessions = defaultdict(dict)

# Interview templates for different roles
INTERVIEW_TEMPLATES = {
    "software_engineer": {
        "title": "Software Engineer",
        "description": "Technical interview for software engineering position",
        "focus_areas": ["technical skills", "problem-solving", "system design", "coding abilities"],
        "sample_questions": [
            "Tell me about a challenging technical problem you've solved recently.",
            "How do you approach debugging complex issues?",
            "Describe your experience with system design.",
            "What's your preferred development methodology and why?"
        ]
    },
    "sales": {
        "title": "Sales Representative",
        "description": "Sales role interview focusing on communication and persuasion",
        "focus_areas": ["communication", "persuasion", "customer relations", "goal achievement"],
        "sample_questions": [
            "Tell me about a time you closed a difficult deal.",
            "How do you handle rejection?",
            "Describe your sales process from lead to close.",
            "How do you build relationships with clients?"
        ]
    },
    "product_manager": {
        "title": "Product Manager",
        "description": "Product management interview",
        "focus_areas": ["product strategy", "stakeholder management", "data-driven decisions", "leadership"],
        "sample_questions": [
            "How do you prioritize features in a product roadmap?",
            "Tell me about a product you've launched from conception to delivery.",
            "How do you handle conflicting stakeholder requirements?",
            "Describe your approach to gathering user feedback."
        ]
    },
    "data_scientist": {
        "title": "Data Scientist",
        "description": "Data science role interview",
        "focus_areas": ["machine learning", "statistical analysis", "data processing", "business impact"],
        "sample_questions": [
            "Explain a machine learning project you've worked on.",
            "How do you validate your models?",
            "Tell me about a time your analysis influenced business decisions.",
            "What's your approach to handling missing data?"
        ]
    },
    "retail_associate": {
        "title": "Retail Associate",
        "description": "Customer service focused retail position",
        "focus_areas": ["customer service", "teamwork", "problem-solving", "sales"],
        "sample_questions": [
            "How would you handle an upset customer?",
            "Describe a time you went above and beyond for a customer.",
            "How do you work in a team environment?",
            "What motivates you in a customer-facing role?"
        ]
    },
    "marketing_manager": {
        "title": "Marketing Manager",
        "description": "Marketing leadership role",
        "focus_areas": ["campaign strategy", "analytics", "creativity", "team leadership"],
        "sample_questions": [
            "Tell me about a successful marketing campaign you've led.",
            "How do you measure marketing effectiveness?",
            "Describe your approach to brand positioning.",
            "How do you stay updated on marketing trends?"
        ]
    }
}

class StartInterviewRequest(BaseModel):
    session_id: str
    role: str
    candidate_name: Optional[str] = "Candidate"

class AnswerRequest(BaseModel):
    session_id: str
    answer: str

class ChatRequest(BaseModel):
    session_id: str
    message: str

def generate_interview_question(role: str, conversation_history: List[Dict], question_count: int) -> str:
    """Generate contextual interview questions using AI"""

    template = INTERVIEW_TEMPLATES.get(role, INTERVIEW_TEMPLATES["software_engineer"])

    # Build context from conversation
    context = "\n".join([
        f"{msg['role']}: {msg['content']}" for msg in conversation_history[-4:]
    ])

    prompt = f"""You are conducting a {template['title']} interview.

Focus areas: {', '.join(template['focus_areas'])}

Conversation so far:
{context}

This is question #{question_count}. Generate the next interview question that:
1. Flows naturally from the conversation
2. Explores one of the focus areas
3. Is appropriate for a {template['title']} position
4. Encourages detailed, specific answers

If the candidate's previous answer was vague, ask a follow-up question to dig deeper.
If they gave a good answer, move to a new topic.

Provide ONLY the question, no additional text."""

    response = model.generate_content(prompt)

    return response.text.strip()

def generate_follow_up_question(role: str, previous_question: str, previous_answer: str) -> Optional[str]:
    """Generate a follow-up question if the answer needs clarification"""

    prompt = f"""You are an experienced interviewer for a {role} position.

Question asked: {previous_question}
Candidate's answer: {previous_answer}

Analyze the answer. If it's vague, lacks specific examples, or could be explored deeper, generate a thoughtful follow-up question.
If the answer was comprehensive and detailed, respond with "MOVE_ON" to indicate we should ask a different question.

Provide ONLY the follow-up question or "MOVE_ON"."""

    response = model.generate_content(prompt)

    response = response.text.strip()
    return None if response == "MOVE_ON" else response

def generate_feedback(role: str, conversation_history: List[Dict]) -> Dict:
    """Generate comprehensive interview feedback"""

    template = INTERVIEW_TEMPLATES.get(role, INTERVIEW_TEMPLATES["software_engineer"])

    # Extract Q&A pairs
    qa_pairs = []
    for i in range(0, len(conversation_history) - 1, 2):
        if i + 1 < len(conversation_history):
            qa_pairs.append({
                "question": conversation_history[i]["content"],
                "answer": conversation_history[i + 1]["content"]
            })

    qa_text = "\n\n".join([
        f"Q: {qa['question']}\nA: {qa['answer']}" for qa in qa_pairs
    ])

    prompt = f"""You are an expert interview coach. Analyze this {template['title']} interview and provide comprehensive feedback.

Interview Transcript:
{qa_text}

Focus areas for this role: {', '.join(template['focus_areas'])}

Provide feedback in the following format:

OVERALL PERFORMANCE
[2-3 sentence summary of overall performance]

STRENGTHS
- [Specific strength 1 with example]
- [Specific strength 2 with example]
- [Specific strength 3 with example]

AREAS FOR IMPROVEMENT
- [Specific area 1 with actionable advice]
- [Specific area 2 with actionable advice]
- [Specific area 3 with actionable advice]

COMMUNICATION SKILLS
[Assessment of communication clarity, structure, and confidence]

TECHNICAL KNOWLEDGE (if applicable)
[Assessment of technical depth and accuracy]

SPECIFIC RECOMMENDATIONS
1. [Actionable recommendation 1]
2. [Actionable recommendation 2]
3. [Actionable recommendation 3]

RATING BY CATEGORY
Communication: [1-10]
Content Quality: [1-10]
Confidence: [1-10]
Technical Knowledge: [1-10]
Overall: [1-10]

Be specific, constructive, and encouraging. Reference actual examples from their answers."""

    response = model.generate_content(prompt)

    return {
        "feedback": response.text,
        "generated_at": datetime.now().isoformat()
    }

@app.get("/api/roles")
async def get_roles():
    """Get available interview roles"""
    return {
        "roles": [
            {"id": key, "title": value["title"], "description": value["description"]}
            for key, value in INTERVIEW_TEMPLATES.items()
        ]
    }

@app.post("/api/interview/start")
async def start_interview(request: StartInterviewRequest):
    """Start a new interview session"""
    try:
        session_id = request.session_id
        role = request.role

        if role not in INTERVIEW_TEMPLATES:
            raise HTTPException(status_code=400, detail="Invalid role")

        # Initialize session
        template = INTERVIEW_TEMPLATES[role]
        interview_sessions[session_id] = {
            "role": role,
            "candidate_name": request.candidate_name,
            "status": "in_progress",
            "conversation": [],
            "question_count": 0,
            "started_at": datetime.now().isoformat()
        }

        # Generate first question
        first_question = f"Hello {request.candidate_name}! Thank you for taking the time to interview for the {template['title']} position. Let's get started. {template['sample_questions'][0]}"

        interview_sessions[session_id]["conversation"].append({
            "role": "interviewer",
            "content": first_question
        })
        interview_sessions[session_id]["question_count"] = 1

        return {
            "status": "success",
            "session_id": session_id,
            "question": first_question,
            "role_info": template
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/interview/answer")
async def submit_answer(request: AnswerRequest):
    """Submit an answer and get the next question or follow-up"""
    try:
        session_id = request.session_id

        if session_id not in interview_sessions:
            raise HTTPException(status_code=404, detail="Session not found")

        session = interview_sessions[session_id]
        role = session["role"]

        # Add answer to conversation
        session["conversation"].append({
            "role": "candidate",
            "content": request.answer
        })

        # Check if we should ask a follow-up
        last_question = session["conversation"][-2]["content"]
        follow_up = generate_follow_up_question(role, last_question, request.answer)

        if follow_up:
            # Ask follow-up
            session["conversation"].append({
                "role": "interviewer",
                "content": follow_up
            })
            return {
                "type": "follow_up",
                "question": follow_up,
                "question_count": session["question_count"]
            }

        # Check if interview should end (after ~5-6 questions)
        if session["question_count"] >= 5:
            session["status"] = "completed"
            feedback = generate_feedback(role, session["conversation"])
            session["feedback"] = feedback["feedback"]

            return {
                "type": "completed",
                "message": "Thank you for completing the interview! I'll now provide you with detailed feedback.",
                "feedback": feedback["feedback"]
            }

        # Generate next question
        session["question_count"] += 1
        next_question = generate_interview_question(
            role,
            session["conversation"],
            session["question_count"]
        )

        session["conversation"].append({
            "role": "interviewer",
            "content": next_question
        })

        return {
            "type": "next_question",
            "question": next_question,
            "question_count": session["question_count"]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/interview/feedback/{session_id}")
async def get_feedback(session_id: str):
    """Get feedback for a completed interview"""
    if session_id not in interview_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    session = interview_sessions[session_id]

    if session["status"] != "completed":
        raise HTTPException(status_code=400, detail="Interview not completed")

    return {
        "feedback": session.get("feedback"),
        "conversation": session["conversation"]
    }

@app.post("/api/interview/end")
async def end_interview(request: ChatRequest):
    """End interview early and get feedback"""
    try:
        session_id = request.session_id

        if session_id not in interview_sessions:
            raise HTTPException(status_code=404, detail="Session not found")

        session = interview_sessions[session_id]
        session["status"] = "completed"

        feedback = generate_feedback(session["role"], session["conversation"])
        session["feedback"] = feedback["feedback"]

        return {
            "status": "success",
            "feedback": feedback["feedback"]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat")
async def chat(request: ChatRequest):
    """General chat endpoint for pre/post interview questions"""
    try:
        session_id = request.session_id
        user_message = request.message

        context = ""
        if session_id in interview_sessions:
            session = interview_sessions[session_id]
            role = INTERVIEW_TEMPLATES[session["role"]]["title"]
            context = f"\n\nContext: You are helping with a {role} interview."

        system_prompt = f"""You are a helpful Interview Practice Partner. You help candidates prepare for job interviews by conducting realistic mock interviews and providing constructive feedback.{context}

Be professional, encouraging, and supportive while maintaining interview realism."""

        prompt_with_system = system_prompt + "\n\nUser: " + user_message + "\n\nAssistant"
        response = model.generate_content(prompt_with_system)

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

            context = ""
            if session_id in interview_sessions:
                session = interview_sessions[session_id]
                role = INTERVIEW_TEMPLATES[session["role"]]["title"]
                context = f"\n\nContext: You are helping with a {role} interview."

            system_prompt = f"""You are a helpful Interview Practice Partner.{context}"""

            prompt_with_system = system_prompt + "\n\nUser: " + message_data["message"] + "\n\nAssistant:"
            response = model.generate_content(prompt_with_system)

            await websocket.send_json({
                "response": response.text,
                "timestamp": datetime.now().isoformat()
            })

    except WebSocketDisconnect:
        print(f"Client {session_id} disconnected")

@app.get("/")
async def root():
    return {"message": "Interview Practice Partner API", "status": "running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
