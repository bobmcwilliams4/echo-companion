"""
ECHO Companion - TTS Service
Text-to-speech generation using ElevenLabs
"""
from __future__ import annotations

from pathlib import Path
from typing import Optional

import aiohttp
from loguru import logger

from app.core.config import settings


class TTSService:
    """Text-to-speech service using ElevenLabs API."""
    
    def __init__(self):
        self.api_key = settings.ELEVENLABS_API_KEY
        self.base_url = "https://api.elevenlabs.io/v1"
        self.output_dir = settings.AUDIO_OUTPUT_DIR
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Voice ID mapping
        self.voice_map = {
            "echo_prime": "21m00Tcm4TlvDq8ikWAM",  # Rachel
            "bree": "EXAVITQu4vr4xnSDxMaL",  # Bella
            "sage": "MF3mGyEYCl7XYWbV9V6O",  # Elli
            "nyx": "jsCqWAovK2LkecY7zXl4",  # Freya
            "thorne": "VR6AewLTigWG4xSOukaG",  # Arnold
        }
    
    async def generate_speech(
        self,
        text: str,
        voice_id: str,
        output_path: Path,
        voice_settings: Optional[dict] = None,
    ) -> Path:
        """Generate speech from text using ElevenLabs."""
        # Resolve voice ID
        resolved_voice_id = self.voice_map.get(voice_id, voice_id)
        
        logger.info(f"Generating TTS for voice {voice_id} ({resolved_voice_id})")
        
        # Default settings
        settings_payload = {
            "stability": 0.5,
            "similarity_boost": 0.75,
            "style": 0.5,
            "use_speaker_boost": True,
        }
        if voice_settings:
            settings_payload.update(voice_settings)
        
        # API request
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.base_url}/text-to-speech/{resolved_voice_id}",
                headers={
                    "xi-api-key": self.api_key,
                    "Content-Type": "application/json",
                },
                json={
                    "text": text,
                    "model_id": "eleven_multilingual_v2",
                    "voice_settings": settings_payload,
                },
            ) as resp:
                if resp.status != 200:
                    error_text = await resp.text()
                    raise RuntimeError(f"ElevenLabs API error: {resp.status} - {error_text}")
                
                audio_data = await resp.read()
        
        # Save to file
        output_path.write_bytes(audio_data)
        logger.info(f"TTS audio saved to {output_path}")
        
        return output_path
    
    async def get_voices(self) -> list[dict]:
        """Get available voices from ElevenLabs."""
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{self.base_url}/voices",
                headers={"xi-api-key": self.api_key},
            ) as resp:
                if resp.status != 200:
                    raise RuntimeError(f"Failed to get voices: {resp.status}")
                data = await resp.json()
                return data.get("voices", [])
    
    def get_voice_id(self, name: str) -> Optional[str]:
        """Get voice ID by name."""
        return self.voice_map.get(name.lower())
