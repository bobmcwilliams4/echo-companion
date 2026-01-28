"""
ECHO WELLNESS - API Routes
Therapeutic AI endpoints for CBT/DBT, emotional tracking, and wellness guidance.
"""

from __future__ import annotations

from typing import Optional, List
from uuid import UUID

from fastapi import APIRouter, HTTPException, Depends
from loguru import logger
from pydantic import BaseModel, Field

from app.services.wellness_service import wellness_service


router = APIRouter(prefix="/wellness", tags=["wellness"])


# =============================================================================
# REQUEST MODELS
# =============================================================================

class StartSessionRequest(BaseModel):
    user_id: UUID
    session_type: str = Field(default="general", description="general, cbt, dbt, mindfulness, crisis")


class LogEmotionRequest(BaseModel):
    session_id: UUID
    primary_emotion: str
    intensity: int = Field(ge=1, le=10)
    secondary_emotions: List[str] = []
    triggers: List[str] = []
    context: Optional[str] = None


class AnalyzeTextRequest(BaseModel):
    text: str = Field(min_length=10)


class CopingRequest(BaseModel):
    emotion: str
    intensity: int = Field(ge=1, le=10)


# =============================================================================
# ENDPOINTS
# =============================================================================

@router.post("/session/start")
async def start_session(request: StartSessionRequest):
    """Start a new wellness session."""
    try:
        session = await wellness_service.start_session(
            user_id=request.user_id,
            session_type=request.session_type
        )
        return {
            "status": "started",
            "session_id": str(session.session_id),
            "session_type": session.session_type,
            "started_at": session.started_at.isoformat()
        }
    except Exception as e:
        logger.error(f"Failed to start session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/session/{session_id}/end")
async def end_session(session_id: UUID, generate_summary: bool = True):
    """End a wellness session."""
    try:
        session = await wellness_service.end_session(
            session_id=session_id,
            generate_summary=generate_summary
        )
        return {
            "status": "completed",
            "session_id": str(session.session_id),
            "duration_minutes": (session.ended_at - session.started_at).seconds // 60,
            "patterns_detected": len(session.detected_patterns),
            "summary": session.summary
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to end session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/emotion/log")
async def log_emotion(request: LogEmotionRequest):
    """Log an emotional state during a session."""
    try:
        state = await wellness_service.log_emotional_state(
            session_id=request.session_id,
            primary_emotion=request.primary_emotion,
            intensity=request.intensity,
            secondary_emotions=request.secondary_emotions,
            triggers=request.triggers,
            context=request.context
        )
        return {
            "status": "logged",
            "emotion": state.primary_emotion,
            "intensity": state.intensity,
            "timestamp": state.timestamp.isoformat()
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/analyze")
async def analyze_text(request: AnalyzeTextRequest):
    """Analyze text for cognitive distortions."""
    patterns = await wellness_service.analyze_text(request.text)
    reframe = await wellness_service.suggest_reframe(request.text, patterns)
    
    return {
        "patterns_detected": len(patterns),
        "patterns": [
            {
                "type": p.distortion_type,
                "confidence": p.confidence,
                "reframe": p.reframe_suggestion
            } for p in patterns
        ],
        "suggested_reframe": reframe
    }



@router.post("/coping/suggest")
async def suggest_coping(request: CopingRequest):
    """Get a coping technique suggestion based on emotional state."""
    technique = await wellness_service.suggest_coping_technique(
        emotion=request.emotion,
        intensity=request.intensity
    )
    return technique


@router.get("/dbt/{category}")
async def get_dbt_skills(category: str, skill: Optional[str] = None):
    """Get DBT skill information."""
    result = await wellness_service.get_dbt_skill(category, skill)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


@router.get("/profile/{user_id}")
async def get_profile(user_id: UUID):
    """Get user's wellness profile."""
    profile = await wellness_service.get_or_create_profile(user_id)
    return {
        "user_id": str(profile.user_id),
        "sessions_completed": profile.sessions_completed,
        "total_minutes": profile.total_session_minutes,
        "streak_days": profile.streak_days,
        "last_session": profile.last_session_date.isoformat() if profile.last_session_date else None,
        "active_goals": profile.active_goals
    }


@router.get("/insights/{user_id}")
async def get_insights(user_id: UUID):
    """Get personalized insights for a user."""
    insights = await wellness_service.get_insights(user_id)
    return insights


@router.get("/breathing/{technique}")
async def get_breathing(technique: str = "box"):
    """Get a guided breathing exercise."""
    exercise = await wellness_service.get_breathing_exercise(technique)
    return exercise


@router.get("/affirmation")
async def get_affirmation(category: str = "general"):
    """Get a random affirmation."""
    affirmation = await wellness_service.get_affirmation(category)
    return {"affirmation": affirmation, "category": category}


@router.get("/journal-prompt")
async def get_journal_prompt(focus: str = "reflection"):
    """Get a journaling prompt."""
    prompt = await wellness_service.get_journal_prompt(focus)
    return prompt


@router.get("/distortions")
async def list_distortions():
    """List all cognitive distortion types."""
    from app.services.wellness_service import COGNITIVE_DISTORTIONS
    return {
        "distortions": [
            {
                "key": key,
                "name": info["name"],
                "description": info["description"],
                "keywords": info["keywords"],
                "reframe": info["reframe"]
            }
            for key, info in COGNITIVE_DISTORTIONS.items()
        ]
    }


@router.get("/health")
async def health_check():
    """Wellness service health check."""
    return {
        "status": "healthy",
        "service": "ECHO WELLNESS",
        "version": "1.0.0",
        "active_sessions": len(wellness_service.sessions),
        "cached_profiles": len(wellness_service.profiles)
    }
