from fastapi import APIRouter
from typing import List, Optional
from pydantic import BaseModel
from src.services.gemini_service import generate_sos_challenge, ChallengeResponse

router = APIRouter()

class HabitSchema(BaseModel):
    id: str
    title: str
    category: str

class ChallengeRequestSchema(BaseModel):
    userId: Optional[str] = "test-user-123"
    habits: Optional[List[HabitSchema]] = None

DEFAULT_TEST_HABITS = [
    {
        "id": "test-habit-1",
        "title": "Beber agua",
        "category": "Nutrición"
    },
    {
        "id": "test-habit-2",
        "title": "Mindfulness",
        "category": "Mental"
    },
    {
        "id": "test-habit-3",
        "title": "Leer 10 páginas",
        "category": "Educación"
    }
]

@router.post("/api/sos-challenge", response_model=ChallengeResponse)
async def create_sos_challenge(request: Optional[ChallengeRequestSchema] = None):
    # Initialize default request if body is missing
    req = request or ChallengeRequestSchema()
    
    # Extract habits or use hardcoded test habits
    if req.habits:
        habits_list = [h.model_dump() for h in req.habits]
    else:
        habits_list = DEFAULT_TEST_HABITS
        
    challenge = await generate_sos_challenge(habits_list)
    return challenge
