"""
AI Video Generation Service for EchoCompanion
ECHO OMEGA PRIME - Authority 11.0

Supports: Grok, Veo, Sora, Runway, Replicate
Features: Generation, Extension, Chaining, Blending
"""

from pathlib import Path
from enum import Enum
from typing import Optional, List
from pydantic import BaseModel, Field
from loguru import logger
import asyncio
import aiohttp
import subprocess
import uuid
import cv2
import numpy as np

# ============================================================================
# CONFIGURATION
# ============================================================================

class VideoModel(str, Enum):
    GROK = "grok"
    VEO = "veo"
    SORA = "sora"
    RUNWAY = "runway"
    REPLICATE = "replicate"

class AspectRatio(str, Enum):
    LANDSCAPE = "16:9"
    PORTRAIT = "9:16"
    SQUARE = "1:1"

class TransitionType(str, Enum):
    FADE = "fade"
    WIPELEFT = "wipeleft"
    WIPERIGHT = "wiperight"
    RADIAL = "radial"
    DISSOLVE = "dissolve"
    CIRCLEOPEN = "circleopen"
    NONE = "none"

# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class GenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=5, max_length=2000)
    duration: int = Field(default=10, ge=5, le=30)
    aspect_ratio: AspectRatio = AspectRatio.LANDSCAPE
    model: VideoModel = VideoModel.GROK
    seed: Optional[int] = None
    consistency: str = "high"
    style_keywords: List[str] = []

class ExtendRequest(BaseModel):
    video_id: str
    prompt: str
    duration: int = Field(default=10, ge=5, le=30)

class ChainRequest(BaseModel):
    scenes: List[dict]  # [{"prompt": str, "duration": int}, ...]
    transition: TransitionType = TransitionType.FADE
    transition_duration: float = Field(default=1.0, ge=0.5, le=3.0)
    output_name: Optional[str] = None

class BlendRequest(BaseModel):
    video_ids: List[str]
    transition: TransitionType = TransitionType.FADE
    transition_duration: float = 1.0

class VideoResponse(BaseModel):
    video_id: str
    status: str
    video_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    duration: Optional[float] = None
    metadata: dict = {}

# ============================================================================
# VIDEO GENERATION SERVICE
# ============================================================================

class VideoGenerationService:
    """Core video generation service with multi-provider support."""
    
    def __init__(
        self,
        output_dir: str = "P:/SOVEREIGN_APPS/EchoCompanion/outputs/videos",
        temp_dir: str = "P:/SOVEREIGN_APPS/EchoCompanion/temp",
        api_keys: Optional[dict] = None
    ):
        self.output_dir = Path(output_dir)
        self.temp_dir = Path(temp_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
        self.api_keys = api_keys or {}
        self._session: Optional[aiohttp.ClientSession] = None
        
        logger.info(f"VideoGenerationService initialized | Output: {self.output_dir}")
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create aiohttp session."""
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession()
        return self._session
    
    async def close(self):
        """Close HTTP session."""
        if self._session and not self._session.closed:
            await self._session.close()
    
    # ========================================================================
    # GENERATION METHODS
    # ========================================================================
    
    async def generate(self, request: GenerateRequest) -> VideoResponse:
        """Generate a single video clip."""
        video_id = str(uuid.uuid4())
        logger.info(f"Generating video {video_id} | Model: {request.model} | Duration: {request.duration}s")
        
        try:
            if request.model == VideoModel.GROK:
                result = await self._generate_grok(request, video_id)
            elif request.model == VideoModel.REPLICATE:
                result = await self._generate_replicate(request, video_id)
            elif request.model == VideoModel.VEO:
                result = await self._generate_veo(request, video_id)
            else:
                # Fallback to Replicate for other models
                result = await self._generate_replicate(request, video_id)
            
            return result
            
        except Exception as e:
            logger.error(f"Generation failed for {video_id}: {e}")
            return VideoResponse(
                video_id=video_id,
                status="failed",
                metadata={"error": str(e)}
            )
    
    async def _generate_grok(self, request: GenerateRequest, video_id: str) -> VideoResponse:
        """Generate using Grok Imagine (Kie.ai)."""
        session = await self._get_session()
        
        # Build enhanced prompt
        prompt = self._enhance_prompt(request)
        
        payload = {
            "prompt": prompt,
            "duration": request.duration,
            "aspect_ratio": request.aspect_ratio.value,
            "consistency": request.consistency
        }
        
        if request.seed:
            payload["seed"] = request.seed
        
        api_key = self.api_keys.get("grok", "")
        headers = {"Authorization": f"Bearer {api_key}"}
        
        # Note: Replace with actual Grok API endpoint
        async with session.post(
            "https://api.grok.ai/v1/video/generate",
            json=payload,
            headers=headers
        ) as resp:
            if resp.status == 200:
                data = await resp.json()
                video_url = data.get("video_url")
                
                # Download video
                output_path = self.output_dir / f"{video_id}.mp4"
                await self._download_video(video_url, output_path)
                
                # Generate thumbnail
                thumb_path = await self._generate_thumbnail(output_path, video_id)
                
                return VideoResponse(
                    video_id=video_id,
                    status="completed",
                    video_url=str(output_path),
                    thumbnail_url=str(thumb_path) if thumb_path else None,
                    duration=request.duration,
                    metadata={"model": "grok", "prompt": prompt}
                )
            else:
                error = await resp.text()
                raise Exception(f"Grok API error: {error}")
    
    async def _generate_replicate(self, request: GenerateRequest, video_id: str) -> VideoResponse:
        """Generate using Replicate API."""
        session = await self._get_session()
        
        prompt = self._enhance_prompt(request)
        
        payload = {
            "version": "latest",  # Use specific model version
            "input": {
                "prompt": prompt,
                "num_frames": request.duration * 24,  # Assuming 24fps
                "width": 1920 if request.aspect_ratio == AspectRatio.LANDSCAPE else 1080,
                "height": 1080 if request.aspect_ratio == AspectRatio.LANDSCAPE else 1920
            }
        }
        
        api_key = self.api_keys.get("replicate", "")
        headers = {
            "Authorization": f"Token {api_key}",
            "Content-Type": "application/json"
        }
        
        async with session.post(
            "https://api.replicate.com/v1/predictions",
            json=payload,
            headers=headers
        ) as resp:
            if resp.status in [200, 201]:
                data = await resp.json()
                prediction_id = data.get("id")
                
                # Poll for completion
                video_url = await self._poll_replicate(prediction_id, headers)
                
                if video_url:
                    output_path = self.output_dir / f"{video_id}.mp4"
                    await self._download_video(video_url, output_path)
                    thumb_path = await self._generate_thumbnail(output_path, video_id)
                    
                    return VideoResponse(
                        video_id=video_id,
                        status="completed",
                        video_url=str(output_path),
                        thumbnail_url=str(thumb_path) if thumb_path else None,
                        duration=request.duration,
                        metadata={"model": "replicate", "prompt": prompt}
                    )
            
            error = await resp.text()
            raise Exception(f"Replicate API error: {error}")
    
    async def _generate_veo(self, request: GenerateRequest, video_id: str) -> VideoResponse:
        """Generate using Google Veo 3.1."""
        # Veo requires Google Cloud / Vertex AI setup
        # This is a placeholder for the actual implementation
        logger.warning("Veo integration requires Google Cloud setup")
        raise NotImplementedError("Veo integration pending")

    # ========================================================================
    # EXTENSION & CHAINING
    # ========================================================================
    
    async def extend(self, request: ExtendRequest) -> VideoResponse:
        """Extend an existing video clip."""
        video_id = str(uuid.uuid4())
        logger.info(f"Extending video {request.video_id} → {video_id}")
        
        # Find original video
        original_path = self.output_dir / f"{request.video_id}.mp4"
        if not original_path.exists():
            raise FileNotFoundError(f"Original video not found: {request.video_id}")
        
        # Extract last frame
        last_frame_path = await self._extract_last_frame(original_path, video_id)
        
        # Generate continuation using last frame as reference
        gen_request = GenerateRequest(
            prompt=f"Continue seamlessly from previous frame: {request.prompt}",
            duration=request.duration,
            model=VideoModel.GROK
        )
        
        continuation = await self.generate(gen_request)
        
        if continuation.status == "completed":
            # Blend original with continuation
            blend_request = BlendRequest(
                video_ids=[request.video_id, continuation.video_id],
                transition=TransitionType.FADE,
                transition_duration=0.5
            )
            return await self.blend(blend_request)
        
        return continuation
    
    async def chain(self, request: ChainRequest) -> VideoResponse:
        """Chain multiple scenes into one video."""
        video_id = str(uuid.uuid4())
        logger.info(f"Chaining {len(request.scenes)} scenes → {video_id}")
        
        clip_paths = []
        
        # Generate each scene
        for i, scene in enumerate(request.scenes):
            logger.info(f"Generating scene {i+1}/{len(request.scenes)}")
            
            gen_request = GenerateRequest(
                prompt=scene.get("prompt", ""),
                duration=scene.get("duration", 10),
                consistency="high",
                style_keywords=["consistent lighting throughout", "seamless transition ready"]
            )
            
            result = await self.generate(gen_request)
            
            if result.status == "completed" and result.video_url:
                clip_paths.append(Path(result.video_url))
            else:
                logger.warning(f"Scene {i+1} generation failed, skipping")
        
        if len(clip_paths) < 2:
            raise Exception("Need at least 2 successful clips to chain")
        
        # Stitch with FFmpeg
        output_path = self.output_dir / f"{video_id}.mp4"
        await self._ffmpeg_chain(
            clip_paths,
            output_path,
            request.transition,
            request.transition_duration
        )
        
        # Get duration
        duration = await self._get_video_duration(output_path)
        thumb_path = await self._generate_thumbnail(output_path, video_id)
        
        return VideoResponse(
            video_id=video_id,
            status="completed",
            video_url=str(output_path),
            thumbnail_url=str(thumb_path) if thumb_path else None,
            duration=duration,
            metadata={
                "scenes": len(request.scenes),
                "transition": request.transition.value
            }
        )
    
    async def blend(self, request: BlendRequest) -> VideoResponse:
        """Blend multiple videos with transitions."""
        video_id = str(uuid.uuid4())
        logger.info(f"Blending {len(request.video_ids)} videos → {video_id}")
        
        # Collect video paths
        clip_paths = []
        for vid in request.video_ids:
            path = self.output_dir / f"{vid}.mp4"
            if path.exists():
                clip_paths.append(path)
            else:
                logger.warning(f"Video not found: {vid}")
        
        if len(clip_paths) < 2:
            raise Exception("Need at least 2 videos to blend")
        
        output_path = self.output_dir / f"{video_id}.mp4"
        await self._ffmpeg_chain(
            clip_paths,
            output_path,
            request.transition,
            request.transition_duration
        )
        
        duration = await self._get_video_duration(output_path)
        thumb_path = await self._generate_thumbnail(output_path, video_id)
        
        return VideoResponse(
            video_id=video_id,
            status="completed",
            video_url=str(output_path),
            thumbnail_url=str(thumb_path) if thumb_path else None,
            duration=duration,
            metadata={"blended_count": len(clip_paths)}
        )
    
    # ========================================================================
    # HELPER METHODS
    # ========================================================================
    
    def _enhance_prompt(self, request: GenerateRequest) -> str:
        """Add consistency keywords to prompt."""
        base_prompt = request.prompt
        keywords = request.style_keywords + [
            "consistent lighting",
            f"high quality {request.aspect_ratio.value}"
        ]
        return f"{base_prompt}. {', '.join(keywords)}"
    
    async def _download_video(self, url: str, output_path: Path):
        """Download video from URL."""
        session = await self._get_session()
        async with session.get(url) as resp:
            if resp.status == 200:
                content = await resp.read()
                output_path.write_bytes(content)
                logger.info(f"Downloaded video to {output_path}")
            else:
                raise Exception(f"Download failed: {resp.status}")
    
    async def _poll_replicate(self, prediction_id: str, headers: dict, timeout: int = 300) -> Optional[str]:
        """Poll Replicate API for completion."""
        session = await self._get_session()
        start_time = asyncio.get_event_loop().time()
        
        while (asyncio.get_event_loop().time() - start_time) < timeout:
            async with session.get(
                f"https://api.replicate.com/v1/predictions/{prediction_id}",
                headers=headers
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    status = data.get("status")
                    
                    if status == "succeeded":
                        output = data.get("output")
                        return output[0] if isinstance(output, list) else output
                    elif status == "failed":
                        raise Exception(f"Prediction failed: {data.get('error')}")
            
            await asyncio.sleep(5)
        
        raise Exception("Prediction timeout")
    
    async def _extract_last_frame(self, video_path: Path, video_id: str) -> Path:
        """Extract last frame from video."""
        frame_path = self.temp_dir / f"{video_id}_last_frame.jpg"
        
        cap = cv2.VideoCapture(str(video_path))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        cap.set(cv2.CAP_PROP_POS_FRAMES, total_frames - 1)
        ret, frame = cap.read()
        cap.release()
        
        if ret:
            cv2.imwrite(str(frame_path), frame)
            return frame_path
        raise Exception("Failed to extract last frame")
    
    async def _generate_thumbnail(self, video_path: Path, video_id: str) -> Optional[Path]:
        """Generate thumbnail from video."""
        thumb_path = self.output_dir / f"{video_id}_thumb.jpg"
        
        try:
            cap = cv2.VideoCapture(str(video_path))
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = cap.read()
            cap.release()
            
            if ret:
                # Resize to thumbnail
                thumb = cv2.resize(frame, (320, 180))
                cv2.imwrite(str(thumb_path), thumb)
                return thumb_path
        except Exception as e:
            logger.warning(f"Thumbnail generation failed: {e}")
        
        return None
    
    async def _get_video_duration(self, video_path: Path) -> float:
        """Get video duration in seconds."""
        cap = cv2.VideoCapture(str(video_path))
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT)
        cap.release()
        return frame_count / fps if fps > 0 else 0
    
    async def _ffmpeg_chain(
        self,
        clip_paths: List[Path],
        output_path: Path,
        transition: TransitionType,
        transition_duration: float
    ):
        """Chain clips with FFmpeg transitions."""
        if transition == TransitionType.NONE:
            # Simple concatenation
            list_file = self.temp_dir / f"{uuid.uuid4()}_list.txt"
            with open(list_file, 'w') as f:
                for path in clip_paths:
                    f.write(f"file '{path}'\n")
            
            cmd = [
                "ffmpeg", "-y", "-f", "concat", "-safe", "0",
                "-i", str(list_file), "-c", "copy", str(output_path)
            ]
        else:
            # Build xfade filter complex
            inputs = " ".join([f'-i "{p}"' for p in clip_paths])
            
            # Calculate offsets (assuming 10s clips)
            filter_parts = []
            for i in range(len(clip_paths) - 1):
                offset = (i + 1) * 10 - transition_duration
                if i == 0:
                    filter_parts.append(
                        f"[0:v][1:v]xfade=transition={transition.value}:"
                        f"duration={transition_duration}:offset={offset}[v1]"
                    )
                else:
                    filter_parts.append(
                        f"[v{i}][{i+1}:v]xfade=transition={transition.value}:"
                        f"duration={transition_duration}:offset={offset}[v{i+1}]"
                    )
            
            filter_complex = ";".join(filter_parts)
            final_output = f"[v{len(clip_paths)-1}]" if len(clip_paths) > 2 else "[v1]"
            
            cmd = f'ffmpeg -y {inputs} -filter_complex "{filter_complex}" -map "{final_output}" "{output_path}"'
        
        # Execute FFmpeg
        logger.info(f"Running FFmpeg chain: {len(clip_paths)} clips")
        
        if isinstance(cmd, list):
            result = subprocess.run(cmd, capture_output=True, text=True)
        else:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        if result.returncode != 0:
            logger.error(f"FFmpeg error: {result.stderr}")
            raise Exception(f"FFmpeg failed: {result.stderr}")
        
        logger.info(f"FFmpeg chain complete: {output_path}")


# ============================================================================
# SINGLETON INSTANCE
# ============================================================================

_service_instance: Optional[VideoGenerationService] = None

def get_video_service(
    output_dir: str = "P:/SOVEREIGN_APPS/EchoCompanion/outputs/videos",
    api_keys: Optional[dict] = None
) -> VideoGenerationService:
    """Get or create video service instance."""
    global _service_instance
    if _service_instance is None:
        _service_instance = VideoGenerationService(output_dir=output_dir, api_keys=api_keys)
    return _service_instance
