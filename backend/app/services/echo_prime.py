"""
Echo Prime AI Service for EchoCompanion
AI-powered companion chat and emotion detection

Service URL: https://audio-intel-249995513427.us-central1.run.app
"""
from __future__ import annotations

from typing import Any
import httpx
from pydantic import BaseModel
from loguru import logger


ECHO_PRIME_URL = "https://audio-intel-249995513427.us-central1.run.app"


class EmotionData(BaseModel):
    """Emotion analysis result."""
    primary_emotion: str
    valence: float
    arousal: float
    intensity: float
    mood: str
    is_urgent: bool = False


class ChatResponse(BaseModel):
    """Chat response from Echo Prime."""
    response: str
    personality: str
    emotion: EmotionData
    model: str
    audio_base64: str | None = None


class TTSResponse(BaseModel):
    """TTS response from Echo Prime."""
    audio_base64: str
    format: str
    emotion_detected: str | None = None


class EchoPrimeService:
    """Echo Prime AI service client for companion chat and emotion."""

    def __init__(self, timeout: float = 30.0):
        self.base_url = ECHO_PRIME_URL
        self.timeout = timeout
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create HTTP client."""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                timeout=self.timeout,
                headers={"Content-Type": "application/json"},
            )
        return self._client

    async def close(self) -> None:
        """Close the HTTP client."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None

    async def chat(
        self,
        message: str,
        character_name: str,
        character_personality: str,
        *,
        personality: str = "bree",  # Default to Bree for warm companion chat
        tts_enabled: bool = False,
        memory_enabled: bool = True,
        user_id: str | None = None,
    ) -> ChatResponse:
        """
        Chat with a companion character via Echo Prime AI.

        Args:
            message: User message
            character_name: The companion character's name
            character_personality: Description of character personality
            personality: Echo Prime personality to use (bree, echo, etc.)
            tts_enabled: Whether to generate TTS audio
            memory_enabled: Whether to enable conversation memory
            user_id: Optional user ID for memory scoping

        Returns:
            ChatResponse with AI response, emotion, and optional audio
        """
        client = await self._get_client()

        system_prompt = f"""You are {character_name}, an AI companion.
Personality: {character_personality}

Guidelines:
- Stay in character as {character_name}
- Be warm, engaging, and supportive
- Remember previous conversations if context is provided
- Express emotions naturally
- Be a good listener and provide thoughtful responses
- Never break character or reveal you're an AI"""

        if user_id:
            system_prompt += f"\nUser ID: {user_id} (for memory context)"

        try:
            response = await client.post(
                "/chat",
                json={
                    "message": message,
                    "personality": personality,
                    "provider": "groq",
                    "detect_emotion": True,
                    "tts_enabled": tts_enabled,
                    "tts_provider": "elevenlabs",
                    "memory_enabled": memory_enabled,
                    "system_prompt": system_prompt,
                },
            )
            response.raise_for_status()
            data = response.json()

            return ChatResponse(
                response=data["response"],
                personality=data.get("personality", personality),
                emotion=EmotionData(**data["emotion"]),
                model=data.get("model", "unknown"),
                audio_base64=data.get("audio_base64"),
            )

        except httpx.HTTPError as e:
            logger.error(f"Echo Prime chat failed: {e}")
            raise

    async def generate_companion_greeting(
        self,
        character_name: str,
        character_personality: str,
        user_name: str | None = None,
    ) -> ChatResponse:
        """Generate a greeting from the companion character."""
        prompt = f"Greet {user_name or 'your friend'} warmly as {character_name} would."

        return await self.chat(
            message=prompt,
            character_name=character_name,
            character_personality=character_personality,
            tts_enabled=True,
        )

    async def generate_tts(
        self,
        text: str,
        personality: str = "bree",
        emotion: str | None = None,
    ) -> TTSResponse:
        """
        Generate TTS audio for companion voice.

        Args:
            text: Text to speak
            personality: Voice personality
            emotion: Optional emotion to convey

        Returns:
            TTSResponse with audio data
        """
        client = await self._get_client()

        try:
            response = await client.post(
                "/tts/base64",
                json={
                    "text": text,
                    "provider": "elevenlabs",
                    "personality": personality,
                    "detect_emotion": True,
                },
            )
            response.raise_for_status()
            data = response.json()

            return TTSResponse(
                audio_base64=data["audio_base64"],
                format=data.get("format", "mp3"),
                emotion_detected=data.get("emotion_detected"),
            )

        except httpx.HTTPError as e:
            logger.error(f"Echo Prime TTS failed: {e}")
            raise

    async def analyze_emotion(self, text: str) -> EmotionData:
        """
        Analyze emotion in user message.

        Args:
            text: Text to analyze

        Returns:
            EmotionData with detected emotion
        """
        client = await self._get_client()

        try:
            response = await client.post(
                "/emotion/analyze",
                json={"text": text},
            )
            response.raise_for_status()
            data = response.json()

            return EmotionData(**data["emotion"])

        except httpx.HTTPError as e:
            logger.error(f"Echo Prime emotion analysis failed: {e}")
            raise

    async def generate_character_backstory(
        self,
        character_name: str,
        character_traits: list[str],
        style: str = "detailed",
    ) -> str:
        """
        Generate backstory for a companion character.

        Args:
            character_name: Name of the character
            character_traits: List of personality traits
            style: 'brief' or 'detailed'

        Returns:
            Generated backstory text
        """
        traits_str = ", ".join(character_traits)
        length = "2-3 sentences" if style == "brief" else "a paragraph"

        prompt = f"""Generate a {style} backstory for an AI companion named {character_name}.
Personality traits: {traits_str}
Keep it in {length}. Make it engaging and memorable."""

        response = await self.chat(
            message=prompt,
            character_name="Story Generator",
            character_personality="Creative writer",
            personality="sage",  # Sage for creative content
            memory_enabled=False,
        )

        return response.response

    async def generate_roleplay_response(
        self,
        scenario: str,
        character_name: str,
        character_personality: str,
        user_action: str,
    ) -> ChatResponse:
        """
        Generate roleplay response for interactive scenarios.

        Args:
            scenario: The current scenario/setting
            character_name: Companion character name
            character_personality: Character personality
            user_action: What the user did/said

        Returns:
            ChatResponse with character's reaction
        """
        prompt = f"""[Scenario: {scenario}]

The user {user_action}

Respond in character as {character_name}. Describe your reaction and response naturally.
Stay in character and be engaging."""

        return await self.chat(
            message=prompt,
            character_name=character_name,
            character_personality=character_personality,
            tts_enabled=True,
        )

    async def check_health(self) -> bool:
        """Check if Echo Prime service is healthy."""
        try:
            client = await self._get_client()
            response = await client.get("/health")
            return response.status_code == 200
        except Exception:
            return False


# Singleton instance
_echo_prime_service: EchoPrimeService | None = None


def get_echo_prime_service() -> EchoPrimeService:
    """Get the Echo Prime service singleton."""
    global _echo_prime_service
    if _echo_prime_service is None:
        _echo_prime_service = EchoPrimeService()
    return _echo_prime_service


async def cleanup_echo_prime() -> None:
    """Cleanup Echo Prime service on shutdown."""
    global _echo_prime_service
    if _echo_prime_service:
        await _echo_prime_service.close()
        _echo_prime_service = None
