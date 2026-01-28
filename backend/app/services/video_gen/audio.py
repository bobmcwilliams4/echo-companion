"""
Audio Integration - ElevenLabs Voice System
"""

import os
from pathlib import Path
from typing import Optional
from loguru import logger

class EchoVoiceSystem:
    """
    Complete voice synthesis system for ECHO PRIME.
    Supports multiple personalities with emotional control.
    """
    
    # ECHO PRIME Voice Matrix
    VOICES = {
        "echo_prime": {
            "voice_id": os.getenv("ECHO_PRIME_VOICE_ID", ""),
            "description": "Deep, authoritative, calm",
            "stability": 0.75,
            "similarity_boost": 0.85,
            "style": 0.5
        },
        "bree": {
            "voice_id": os.getenv("BREE_VOICE_ID", ""),
            "description": "Warm, friendly, supportive",
            "stability": 0.65,
            "similarity_boost": 0.80,
            "style": 0.6
        },
        "gs343": {
            "voice_id": os.getenv("GS343_VOICE_ID", ""),
            "description": "Mechanical, precise, robotic",
            "stability": 0.90,
            "similarity_boost": 0.70,
            "style": 0.2
        },
        "commander": {
            "voice_id": os.getenv("COMMANDER_VOICE_ID", ""),
            "description": "Bobby's voice - Texas authority",
            "stability": 0.70,
            "similarity_boost": 0.95,
            "style": 0.3
        }
    }
    
    # Emotional Modifiers
    EMOTIONS = {
        "neutral": {"stability": 0, "style": 0},
        "excited": {"stability": -0.1, "style": +0.2},
        "serious": {"stability": +0.1, "style": -0.2},
        "warm": {"stability": -0.05, "style": +0.15},
        "urgent": {"stability": -0.15, "style": +0.1},
        "contemplative": {"stability": +0.1, "style": +0.1}
    }
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("ELEVENLABS_API_KEY")
        self.output_dir = Path("./audio_output")
        self.output_dir.mkdir(exist_ok=True)
        
        self._client = None
    
    @property
    def client(self):
        """Lazy load ElevenLabs client"""
        if self._client is None:
            try:
                from elevenlabs.client import ElevenLabs
                self._client = ElevenLabs(api_key=self.api_key)
            except ImportError:
                logger.error("elevenlabs package not installed")
                raise
        return self._client
    
    def apply_emotion(self, base_config: dict, emotion: str) -> dict:
        """Apply emotional modifier to voice settings"""
        if emotion not in self.EMOTIONS:
            return base_config
        
        mod = self.EMOTIONS[emotion]
        
        return {
            "stability": max(0, min(1, base_config["stability"] + mod["stability"])),
            "similarity_boost": base_config["similarity_boost"],
            "style": max(0, min(1, base_config["style"] + mod["style"]))
        }
    
    def generate_speech(self, text: str, voice_name: str = "echo_prime",
                        emotion: str = "neutral",
                        model: str = "eleven_turbo_v2_5") -> bytes:
        """Generate speech with voice and emotion"""
        from elevenlabs import Voice, VoiceSettings
        
        if voice_name not in self.VOICES:
            raise ValueError(f"Unknown voice: {voice_name}")
        
        voice_config = self.VOICES[voice_name]
        settings = self.apply_emotion(voice_config, emotion)
        
        audio = self.client.generate(
            text=text,
            voice=Voice(
                voice_id=voice_config["voice_id"],
                settings=VoiceSettings(
                    stability=settings["stability"],
                    similarity_boost=settings["similarity_boost"],
                    style=settings["style"],
                    use_speaker_boost=True
                )
            ),
            model=model
        )
        
        return audio
    
    def generate_with_ssml(self, ssml_text: str, 
                           voice_name: str = "echo_prime") -> bytes:
        """Generate speech with SSML markup for fine control"""
        voice_config = self.VOICES[voice_name]
        
        audio = self.client.generate(
            text=ssml_text,
            voice=voice_config["voice_id"],
            model="eleven_turbo_v2_5"
        )
        
        return audio
    
    def save_audio(self, audio: bytes, filename: str) -> str:
        """Save audio to file"""
        from elevenlabs import save
        
        path = self.output_dir / filename
        save(audio, str(path))
        logger.info(f"Audio saved: {path}")
        return str(path)
    
    async def generate_dialog(self, script: list[dict]) -> list[str]:
        """
        Generate multi-character dialog asynchronously.
        
        script = [
            {"voice": "echo_prime", "text": "Systems online.", "emotion": "neutral"},
            {"voice": "commander", "text": "Begin the sequence.", "emotion": "serious"},
        ]
        """
        import asyncio
        
        async def gen_line(line: dict, index: int) -> str:
            audio = await asyncio.to_thread(
                self.generate_speech,
                line["text"],
                line.get("voice", "echo_prime"),
                line.get("emotion", "neutral")
            )
            
            filename = f"dialog_{index:03d}_{line.get('voice', 'echo')}.mp3"
            return self.save_audio(audio, filename)
        
        tasks = [gen_line(line, i) for i, line in enumerate(script)]
        return await asyncio.gather(*tasks)
    
    def concatenate_dialog(self, audio_files: list[str],
                           output: str = "dialog.mp3",
                           gap_ms: int = 500) -> str:
        """Concatenate dialog files with gaps using FFmpeg"""
        import subprocess
        
        inputs = " ".join([f'-i "{f}"' for f in audio_files])
        
        filter_parts = []
        for i in range(len(audio_files)):
            if i < len(audio_files) - 1:
                filter_parts.append(f"[{i}:a]apad=pad_dur={gap_ms}ms[a{i}]")
            else:
                filter_parts.append(f"[{i}:a]acopy[a{i}]")
        
        concat_inputs = "".join([f"[a{i}]" for i in range(len(audio_files))])
        filter_parts.append(f"{concat_inputs}concat=n={len(audio_files)}:v=0:a=1[out]")
        
        filter_complex = ";".join(filter_parts)
        output_path = str(self.output_dir / output)
        
        cmd = f'ffmpeg -y {inputs} -filter_complex "{filter_complex}" -map "[out]" "{output_path}"'
        subprocess.run(cmd, shell=True, check=True)
        
        logger.info(f"Dialog concatenated: {output_path}")
        return output_path
