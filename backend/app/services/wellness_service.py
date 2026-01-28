"""
ECHO WELLNESS SERVICE
Therapeutic AI companion with CBT/DBT techniques, pattern detection, and emotional intelligence.

Part of ECHO Companion Platform - Synthetic Intelligence Module
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, List, Dict, Any
from uuid import UUID, uuid4

from loguru import logger
from pydantic import BaseModel, Field

from app.core.config import settings


# =============================================================================
# COGNITIVE DISTORTION PATTERNS (Beck's CBT Model)
# =============================================================================

COGNITIVE_DISTORTIONS = {
    "all_or_nothing": {
        "name": "All-or-Nothing Thinking",
        "description": "Seeing things in black and white categories",
        "keywords": ["always", "never", "completely", "totally", "perfect", "ruined", "failure"],
        "reframe": "Consider the gray areas. Most situations aren't entirely good or bad."
    },
    "overgeneralization": {
        "name": "Overgeneralization", 
        "description": "Seeing a single negative event as a never-ending pattern",
        "keywords": ["everyone", "no one", "nothing", "everything", "always happens"],
        "reframe": "This is one event. Look for evidence that contradicts this pattern."
    },
    "mental_filter": {
        "name": "Mental Filter",
        "description": "Dwelling on negatives while filtering out positives",
        "keywords": ["but", "however", "doesn't matter", "ruined by"],
        "reframe": "What positive aspects am I overlooking?"
    },
    "disqualifying_positive": {
        "name": "Disqualifying the Positive",
        "description": "Rejecting positive experiences as not counting",
        "keywords": ["doesn't count", "lucky", "fluke", "anyone could"],
        "reframe": "Why shouldn't this positive count? What evidence supports it?"
    },
    "jumping_to_conclusions": {
        "name": "Jumping to Conclusions",
        "description": "Making negative interpretations without evidence",
        "keywords": ["probably", "must think", "will definitely", "I know they"],
        "reframe": "What evidence do I actually have? Am I mind-reading?"
    },
    "magnification": {
        "name": "Magnification/Minimization",
        "description": "Exaggerating negatives or shrinking positives",
        "keywords": ["catastrophe", "disaster", "horrible", "unbearable", "just a little"],
        "reframe": "Am I blowing this out of proportion? What's the realistic impact?"
    },
    "emotional_reasoning": {
        "name": "Emotional Reasoning",
        "description": "Assuming feelings reflect reality",
        "keywords": ["I feel", "feels like", "seems like I am"],
        "reframe": "Feelings aren't facts. What's the objective evidence?"
    },
    "should_statements": {
        "name": "Should Statements",
        "description": "Using 'should', 'must', 'ought' to motivate yourself",
        "keywords": ["should", "must", "ought", "have to", "supposed to"],
        "reframe": "Replace 'should' with 'I would prefer' or 'It would be helpful if'"
    },
    "labeling": {
        "name": "Labeling",
        "description": "Attaching negative labels to self or others",
        "keywords": ["I'm a", "they're a", "loser", "idiot", "failure", "worthless"],
        "reframe": "Describe the behavior, not the person. One action doesn't define identity."
    },
    "personalization": {
        "name": "Personalization",
        "description": "Blaming yourself for things outside your control",
        "keywords": ["my fault", "because of me", "I caused", "I should have"],
        "reframe": "What factors were actually within my control?"
    }
}


# =============================================================================
# DBT SKILLS
# =============================================================================

DBT_SKILLS = {
    "mindfulness": {
        "observe": "Notice thoughts, feelings, and sensations without judgment",
        "describe": "Put words to your experience using facts",
        "participate": "Fully engage in the present moment"
    },
    "distress_tolerance": {
        "tipp": "Temperature, Intense exercise, Paced breathing, Progressive relaxation",
        "accepts": "Activities, Contributing, Comparisons, Emotions, Pushing away, Thoughts, Sensations",
        "improve": "Imagery, Meaning, Prayer, Relaxation, One thing, Vacation, Encouragement"
    },
    "emotion_regulation": {
        "please": "Physical illness, Eating, Avoiding substances, Sleep, Exercise",
        "opposite_action": "Act opposite to the emotion's urge",
        "check_facts": "Challenge emotional interpretations with evidence"
    },
    "interpersonal_effectiveness": {
        "dear_man": "Describe, Express, Assert, Reinforce, Mindful, Appear confident, Negotiate",
        "give": "Gentle, Interested, Validate, Easy manner",
        "fast": "Fair, Apologies (no excessive), Stick to values, Truthful"
    }
}


# =============================================================================
# DATA MODELS
# =============================================================================

class EmotionalState(BaseModel):
    """User's emotional state at a point in time."""
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    primary_emotion: str
    intensity: int = Field(ge=1, le=10)
    secondary_emotions: List[str] = []
    triggers: List[str] = []
    context: Optional[str] = None


class CognitivePattern(BaseModel):
    """Detected cognitive pattern."""
    distortion_type: str
    evidence: str
    confidence: float = Field(ge=0.0, le=1.0)
    reframe_suggestion: str


class WellnessSession(BaseModel):
    """A wellness/therapy session."""
    session_id: UUID = Field(default_factory=uuid4)
    user_id: UUID
    started_at: datetime = Field(default_factory=datetime.utcnow)
    ended_at: Optional[datetime] = None
    session_type: str = "general"  # general, cbt, dbt, mindfulness, crisis
    emotional_states: List[EmotionalState] = []
    detected_patterns: List[CognitivePattern] = []
    insights: List[str] = []
    exercises_completed: List[str] = []
    summary: Optional[str] = None


class UserWellnessProfile(BaseModel):
    """User's wellness profile and history."""
    user_id: UUID
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Pattern tracking
    common_distortions: Dict[str, int] = {}  # distortion_type -> count
    emotional_baseline: Dict[str, float] = {}  # emotion -> average intensity
    triggers: Dict[str, int] = {}  # trigger -> count
    
    # Growth tracking
    sessions_completed: int = 0
    total_session_minutes: int = 0
    streak_days: int = 0
    last_session_date: Optional[datetime] = None
    
    # Goals
    active_goals: List[str] = []
    completed_goals: List[str] = []
    
    # Preferences
    preferred_techniques: List[str] = []
    avoided_topics: List[str] = []


# =============================================================================
# WELLNESS SERVICE
# =============================================================================

class WellnessService:
    """
    ECHO WELLNESS - Therapeutic AI Companion Service
    
    Provides CBT/DBT techniques, emotional pattern detection,
    and personalized wellness guidance.
    """
    
    def __init__(self):
        self.sessions: Dict[UUID, WellnessSession] = {}
        self.profiles: Dict[UUID, UserWellnessProfile] = {}
        self.crystal_path = Path("O:/ECHO_OMEGA_PRIME/MEMORY_ORCHESTRATION/WELLNESS_CRYSTALS")
        self.crystal_path.mkdir(parents=True, exist_ok=True)
        logger.info("WellnessService initialized")
    
    async def start_session(
        self, 
        user_id: UUID, 
        session_type: str = "general"
    ) -> WellnessSession:
        """Start a new wellness session."""
        session = WellnessSession(user_id=user_id, session_type=session_type)
        self.sessions[session.session_id] = session
        logger.info(f"Started {session_type} session {session.session_id} for user {user_id}")
        return session
    
    async def end_session(
        self, 
        session_id: UUID,
        generate_summary: bool = True
    ) -> WellnessSession:
        """End a wellness session and optionally generate summary."""
        session = self.sessions.get(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        session.ended_at = datetime.utcnow()
        
        if generate_summary:
            session.summary = await self._generate_session_summary(session)
        
        await self._update_profile_from_session(session)
        await self._save_session_crystal(session)
        
        logger.info(f"Ended session {session_id}")
        return session

    
    async def analyze_text(self, text: str) -> List[CognitivePattern]:
        """Analyze text for cognitive distortions."""
        patterns = []
        text_lower = text.lower()
        
        for distortion_key, distortion_info in COGNITIVE_DISTORTIONS.items():
            keyword_matches = sum(1 for kw in distortion_info["keywords"] if kw in text_lower)
            
            if keyword_matches > 0:
                confidence = min(keyword_matches * 0.25, 0.9)
                patterns.append(CognitivePattern(
                    distortion_type=distortion_key,
                    evidence=f"Found {keyword_matches} indicator(s)",
                    confidence=confidence,
                    reframe_suggestion=distortion_info["reframe"]
                ))
        
        patterns.sort(key=lambda x: x.confidence, reverse=True)
        return patterns[:3]
    
    async def suggest_reframe(self, text: str, patterns: List[CognitivePattern]) -> str:
        """Generate a cognitive reframe suggestion."""
        if not patterns:
            return "Your thinking seems balanced. Continue observing your thoughts mindfully."
        
        top_pattern = patterns[0]
        distortion = COGNITIVE_DISTORTIONS.get(top_pattern.distortion_type, {})
        
        return f"""I notice some {distortion.get('name', 'cognitive patterns')} in your thinking.

**What I observed:** {distortion.get('description', '')}

**Reframe suggestion:** {top_pattern.reframe_suggestion}

**Try this:** What would you tell a friend who expressed this same thought?"""
    
    async def log_emotional_state(
        self,
        session_id: UUID,
        primary_emotion: str,
        intensity: int,
        secondary_emotions: List[str] = None,
        triggers: List[str] = None,
        context: str = None
    ) -> EmotionalState:
        """Log an emotional state during a session."""
        session = self.sessions.get(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        state = EmotionalState(
            primary_emotion=primary_emotion,
            intensity=intensity,
            secondary_emotions=secondary_emotions or [],
            triggers=triggers or [],
            context=context
        )
        
        session.emotional_states.append(state)
        logger.debug(f"Logged emotional state: {primary_emotion} ({intensity}/10)")
        return state
    
    async def get_dbt_skill(self, category: str, skill: str = None) -> Dict[str, Any]:
        """Get DBT skill information."""
        if category not in DBT_SKILLS:
            return {"error": f"Category '{category}' not found"}
        
        if skill:
            skill_info = DBT_SKILLS[category].get(skill)
            if skill_info:
                return {"category": category, "skill": skill, "description": skill_info}
            return {"error": f"Skill '{skill}' not found in {category}"}
        
        return {"category": category, "skills": DBT_SKILLS[category]}
    
    async def suggest_coping_technique(self, emotion: str, intensity: int) -> Dict[str, Any]:
        """Suggest a coping technique based on emotional state."""
        
        if intensity >= 7:  # High intensity - distress tolerance
            return {
                "category": "Distress Tolerance",
                "technique": "TIPP",
                "description": DBT_SKILLS["distress_tolerance"]["tipp"],
                "steps": [
                    "Temperature: Hold ice or splash cold water on face",
                    "Intense Exercise: Do jumping jacks for 5 min",
                    "Paced Breathing: Breathe out longer than you breathe in",
                    "Progressive Relaxation: Tense and release muscle groups"
                ],
                "urgency": "immediate"
            }
        elif intensity >= 4:  # Medium - emotion regulation
            return {
                "category": "Emotion Regulation",
                "technique": "Check the Facts",
                "description": DBT_SKILLS["emotion_regulation"]["check_facts"],
                "steps": [
                    "What event triggered my emotion?",
                    "What are my interpretations/assumptions?",
                    "Am I assuming a threat? What's the actual probability?",
                    "Does my emotional intensity fit the facts?"
                ],
                "urgency": "moderate"
            }
        else:  # Low intensity - mindfulness
            return {
                "category": "Mindfulness",
                "technique": "5-4-3-2-1 Grounding",
                "description": "Ground yourself in the present moment",
                "steps": [
                    "Notice 5 things you can see",
                    "Notice 4 things you can touch",
                    "Notice 3 things you can hear",
                    "Notice 2 things you can smell",
                    "Notice 1 thing you can taste"
                ],
                "urgency": "preventive"
            }

    
    async def get_or_create_profile(self, user_id: UUID) -> UserWellnessProfile:
        """Get or create a user's wellness profile."""
        if user_id in self.profiles:
            return self.profiles[user_id]
        
        # Try to load from crystal
        crystal_file = self.crystal_path / f"profile_{user_id}.json"
        if crystal_file.exists():
            data = json.loads(crystal_file.read_text())
            profile = UserWellnessProfile(**data)
            self.profiles[user_id] = profile
            return profile
        
        # Create new profile
        profile = UserWellnessProfile(user_id=user_id)
        self.profiles[user_id] = profile
        return profile
    
    async def get_insights(self, user_id: UUID) -> Dict[str, Any]:
        """Generate insights for a user based on their history."""
        profile = await self.get_or_create_profile(user_id)
        
        # Top distortions
        top_distortions = sorted(
            profile.common_distortions.items(),
            key=lambda x: x[1],
            reverse=True
        )[:3]
        
        # Common triggers
        common_triggers = sorted(
            profile.triggers.items(),
            key=lambda x: x[1],
            reverse=True
        )[:5]
        
        # Growth areas based on top distortions
        growth_areas = []
        for distortion, _ in top_distortions:
            if distortion in COGNITIVE_DISTORTIONS:
                growth_areas.append(f"Work on recognizing {COGNITIVE_DISTORTIONS[distortion]['name']}")
        
        # Personalized recommendations
        recommendations = []
        if profile.sessions_completed < 5:
            recommendations.append("Build consistency with daily check-ins")
        if "anxiety" in str(profile.emotional_baseline).lower():
            recommendations.append("Practice 5-4-3-2-1 grounding daily")
        if profile.streak_days > 7:
            recommendations.append("Great streak! Consider adding journaling")
        
        return {
            "sessions_completed": profile.sessions_completed,
            "total_minutes": profile.total_session_minutes,
            "streak_days": profile.streak_days,
            "top_distortions": top_distortions,
            "common_triggers": common_triggers,
            "emotional_patterns": profile.emotional_baseline,
            "growth_areas": growth_areas,
            "recommendations": recommendations
        }
    
    async def _generate_session_summary(self, session: WellnessSession) -> str:
        """Generate a summary for a completed session."""
        duration = (session.ended_at - session.started_at).seconds // 60 if session.ended_at else 0
        
        emotions_str = ", ".join([
            f"{s.primary_emotion} ({s.intensity}/10)" 
            for s in session.emotional_states[-3:]
        ]) if session.emotional_states else "No emotions logged"
        
        patterns_str = ", ".join([
            p.distortion_type for p in session.detected_patterns
        ]) if session.detected_patterns else "No patterns detected"
        
        return f"""Session Summary ({session.session_type})
Duration: {duration} minutes
Emotional Journey: {emotions_str}
Patterns Addressed: {patterns_str}
Exercises: {len(session.exercises_completed)} completed
Insights Gained: {len(session.insights)}"""
    
    async def _update_profile_from_session(self, session: WellnessSession) -> None:
        """Update user profile based on completed session."""
        profile = await self.get_or_create_profile(session.user_id)
        
        # Update session stats
        profile.sessions_completed += 1
        if session.ended_at and session.started_at:
            profile.total_session_minutes += (session.ended_at - session.started_at).seconds // 60
        
        # Update streak
        today = datetime.utcnow().date()
        if profile.last_session_date:
            last_date = profile.last_session_date.date()
            if (today - last_date).days == 1:
                profile.streak_days += 1
            elif (today - last_date).days > 1:
                profile.streak_days = 1
        else:
            profile.streak_days = 1
        profile.last_session_date = datetime.utcnow()
        
        # Update distortion tracking
        for pattern in session.detected_patterns:
            profile.common_distortions[pattern.distortion_type] = \
                profile.common_distortions.get(pattern.distortion_type, 0) + 1
        
        # Update trigger tracking
        for state in session.emotional_states:
            for trigger in state.triggers:
                profile.triggers[trigger] = profile.triggers.get(trigger, 0) + 1
        
        # Update emotional baseline (rolling average)
        for state in session.emotional_states:
            current = profile.emotional_baseline.get(state.primary_emotion, 5.0)
            profile.emotional_baseline[state.primary_emotion] = (current + state.intensity) / 2
        
        profile.updated_at = datetime.utcnow()
        await self._save_profile_crystal(profile)

    
    async def _save_session_crystal(self, session: WellnessSession) -> None:
        """Save session to crystal memory."""
        crystal_file = self.crystal_path / f"session_{session.session_id}.json"
        crystal_file.write_text(session.model_dump_json(indent=2))
        logger.debug(f"Saved session crystal: {crystal_file}")
    
    async def _save_profile_crystal(self, profile: UserWellnessProfile) -> None:
        """Save profile to crystal memory."""
        crystal_file = self.crystal_path / f"profile_{profile.user_id}.json"
        crystal_file.write_text(profile.model_dump_json(indent=2))
        logger.debug(f"Saved profile crystal: {crystal_file}")
    
    async def get_breathing_exercise(self, technique: str = "box") -> Dict[str, Any]:
        """Get a guided breathing exercise."""
        exercises = {
            "box": {
                "name": "Box Breathing",
                "description": "Navy SEAL technique for calm and focus",
                "inhale": 4, "hold": 4, "exhale": 4, "hold_out": 4,
                "cycles": 4
            },
            "478": {
                "name": "4-7-8 Breathing",
                "description": "Dr. Weil's relaxation technique",
                "inhale": 4, "hold": 7, "exhale": 8, "hold_out": 0,
                "cycles": 4
            },
            "calm": {
                "name": "Calming Breath",
                "description": "Extended exhale for parasympathetic activation",
                "inhale": 4, "hold": 2, "exhale": 6, "hold_out": 0,
                "cycles": 6
            }
        }
        return exercises.get(technique, exercises["box"])
    
    async def get_affirmation(self, category: str = "general") -> str:
        """Get a random affirmation."""
        affirmations = {
            "general": [
                "I am capable of handling whatever comes my way.",
                "My feelings are valid, and I can work through them.",
                "I choose to focus on what I can control.",
                "Every day I am growing and improving.",
                "I deserve peace and happiness."
            ],
            "anxiety": [
                "This feeling is temporary. It will pass.",
                "I am safe in this present moment.",
                "I have survived difficult times before.",
                "I can take this one breath at a time.",
                "My anxiety does not define me."
            ],
            "depression": [
                "Small steps still count as progress.",
                "I am worthy of love and connection.",
                "This darkness is not permanent.",
                "I have value even when I can't feel it.",
                "Tomorrow is a new opportunity."
            ],
            "self_esteem": [
                "I am enough exactly as I am.",
                "My worth is not determined by others' opinions.",
                "I celebrate my unique qualities.",
                "I forgive myself for past mistakes.",
                "I am proud of how far I've come."
            ]
        }
        import random
        return random.choice(affirmations.get(category, affirmations["general"]))
    
    async def get_journal_prompt(self, focus: str = "reflection") -> Dict[str, Any]:
        """Get a journaling prompt."""
        prompts = {
            "reflection": {
                "prompt": "What emotions showed up for you today? What might they be telling you?",
                "follow_ups": [
                    "When did you first notice this feeling?",
                    "What thoughts accompanied this emotion?",
                    "How did your body feel?"
                ]
            },
            "gratitude": {
                "prompt": "List three things you're grateful for today, no matter how small.",
                "follow_ups": [
                    "Why does each of these matter to you?",
                    "How did you contribute to any of these?",
                    "Who might you share this gratitude with?"
                ]
            },
            "growth": {
                "prompt": "Describe a challenge you faced recently. What did you learn from it?",
                "follow_ups": [
                    "What strengths did you use to cope?",
                    "What would you do differently?",
                    "How has this experience shaped you?"
                ]
            },
            "future": {
                "prompt": "Imagine your ideal day one year from now. Describe it in detail.",
                "follow_ups": [
                    "What small step could you take today toward this vision?",
                    "What obstacles might you encounter?",
                    "Who could support you on this journey?"
                ]
            }
        }
        return prompts.get(focus, prompts["reflection"])


# =============================================================================
# GLOBAL INSTANCE
# =============================================================================

wellness_service = WellnessService()
