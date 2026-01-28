"""
ECHO Companion - Video Generation Service
Generates lip-synced avatar videos using MuseTalk
"""
from __future__ import annotations

import asyncio
import shutil
import subprocess
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

from loguru import logger

from app.core.config import settings
from app.services.tts_service import TTSService
from app.schemas.generation import VideoGenerationRequest, VideoGenerationResult, JobStatus


class VideoGenerator:
    """Handles video generation with lip-sync via MuseTalk."""
    
    def __init__(self):
        self.musetalk_dir = settings.MUSETALK_DIR
        self.output_dir = settings.VIDEO_OUTPUT_DIR
        self.temp_dir = settings.TEMP_DIR / "video_gen"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
        self.tts_service = TTSService()
        
        # MuseTalk paths
        self.musetalk_python = self.musetalk_dir / "venv" / "Scripts" / "python.exe"
        self.inference_script = self.musetalk_dir / "scripts" / "inference.py"
    
    async def generate_video(self, request: VideoGenerationRequest) -> VideoGenerationResult:
        """Generate a lip-synced video from text and character image."""
        job_id = str(uuid.uuid4())
        start_time = datetime.utcnow()
        job_dir = self.temp_dir / job_id
        job_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Starting video generation job {job_id}")
        
        try:
            # Step 1: Generate TTS audio
            logger.info(f"[{job_id}] Generating TTS audio...")
            audio_path = await self._generate_audio(
                text=request.text,
                voice_id=request.voice_id,
                voice_settings=request.voice_settings,
                job_dir=job_dir,
            )
            
            # Step 2: Get source image
            logger.info(f"[{job_id}] Preparing source image...")
            image_path = await self._prepare_image(
                image_url=request.image_url,
                character_id=request.character_id,
                job_dir=job_dir,
            )
            
            # Step 3: Run MuseTalk inference
            logger.info(f"[{job_id}] Running lip-sync inference...")
            video_path = await self._run_musetalk(
                image_path=image_path,
                audio_path=audio_path,
                job_dir=job_dir,
                job_id=job_id,
                fps=request.fps,
            )
            
            # Step 4: Post-process and move to output
            output_path = self.output_dir / f"{job_id}.mp4"
            shutil.move(str(video_path), str(output_path))
            
            # Calculate stats
            end_time = datetime.utcnow()
            duration = (end_time - start_time).total_seconds()
            file_size = output_path.stat().st_size
            
            logger.info(f"[{job_id}] Video generation completed in {duration:.1f}s")
            
            return VideoGenerationResult(
                job_id=job_id,
                status=JobStatus.COMPLETED,
                video_url=str(output_path),
                audio_url=str(audio_path),
                generation_time_seconds=duration,
                file_size_bytes=file_size,
            )
            
        except Exception as e:
            logger.error(f"[{job_id}] Video generation failed: {e}")
            return VideoGenerationResult(
                job_id=job_id,
                status=JobStatus.FAILED,
                error_message=str(e),
            )
        finally:
            # Cleanup temp files
            if job_dir.exists():
                shutil.rmtree(job_dir, ignore_errors=True)
    
    async def _generate_audio(
        self,
        text: str,
        voice_id: Optional[str],
        voice_settings: Optional[dict],
        job_dir: Path,
    ) -> Path:
        """Generate TTS audio for the video."""
        audio_path = job_dir / "audio.mp3"
        await self.tts_service.generate_speech(
            text=text,
            voice_id=voice_id or settings.ELEVENLABS_DEFAULT_VOICE,
            output_path=audio_path,
            voice_settings=voice_settings,
        )
        return audio_path
    
    async def _prepare_image(
        self,
        image_url: Optional[str],
        character_id: Optional[str],
        job_dir: Path,
    ) -> Path:
        """Prepare the source image for lip-sync."""
        image_path = job_dir / "source.png"
        
        if image_url:
            # Download from URL
            import aiohttp
            async with aiohttp.ClientSession() as session:
                async with session.get(image_url) as resp:
                    image_data = await resp.read()
            image_path.write_bytes(image_data)
        elif character_id:
            # TODO: Load from character database
            raise ValueError("Character lookup not yet implemented")
        else:
            raise ValueError("Either image_url or character_id required")
        
        return image_path
    
    async def _run_musetalk(
        self,
        image_path: Path,
        audio_path: Path,
        job_dir: Path,
        job_id: str,
        fps: int = 25,
    ) -> Path:
        """Run MuseTalk inference to generate lip-synced video."""
        output_path = job_dir / "output.mp4"
        
        cmd = [
            str(self.musetalk_python),
            str(self.inference_script),
            "--image", str(image_path),
            "--audio", str(audio_path),
            "--output", str(output_path),
            "--fps", str(fps),
        ]
        
        logger.debug(f"Running MuseTalk: {' '.join(cmd)}")
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=str(self.musetalk_dir),
        )
        
        stdout, stderr = await process.communicate()
        
        if process.returncode != 0:
            raise RuntimeError(f"MuseTalk failed: {stderr.decode()}")
        
        if not output_path.exists():
            raise RuntimeError("MuseTalk produced no output")
        
        return output_path
