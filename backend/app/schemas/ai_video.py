"""
ECHO Companion - AI Video Generation Schemas
Ultimate Guide to AI Video Generation 2026 Integration
Multi-provider video generation with chaining, transitions, and face consistency
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional, Any

from pydantic import BaseModel, Field, validator


# ============================================================
# VIDEO PROVIDER ENUMS
# ============================================================

class VideoProvider(str, Enum):
    """AI video generation providers."""
    GROK_KIE = "grok_kie"          # Grok/Kie.ai - 15s clips
    VEO_3 = "veo_3"                # Google Veo 3.1 - 30s clips
    SORA_2 = "sora_2"              # OpenAI Sora 2 - 20s clips
    NANO_BANANA = "nano_banana"    # Nano Banana - 30s clips
    INVIDEO = "invideo"            # InVideo AI - 2+ min
    RUNWAY = "runway"              # Runway Gen-3 - 16s clips
    STABILITY = "stability"        # Stability AI - 4s clips
    PIKA = "pika"                  # Pika Labs - 3s clips
    LUMA = "luma"                  # Luma Dream Machine - 5s clips
    AUTO = "auto"                  # Auto-select best provider


class TransitionType(str, Enum):
    """FFmpeg xfade transition types."""
    FADE = "fade"
    FADEBLACK = "fadeblack"
    FADEWHITE = "fadewhite"
    DISTANCE = "distance"
    WIPELEFT = "wipeleft"
    WIPERIGHT = "wiperight"
    WIPEUP = "wipeup"
    WIPEDOWN = "wipedown"
    SLIDELEFT = "slideleft"
    SLIDERIGHT = "slideright"
    SLIDEUP = "slideup"
    SLIDEDOWN = "slidedown"
    SMOOTHLEFT = "smoothleft"
    SMOOTHRIGHT = "smoothright"
    CIRCLECROP = "circlecrop"
    CIRCLECLOSE = "circleclose"
    CIRCLEOPEN = "circleopen"
    DISSOLVE = "dissolve"


class BlendMode(str, Enum):
    """Video blending modes."""
    OVERLAY = "overlay"
    MULTIPLY = "multiply"
    SCREEN = "screen"
    DIFFERENCE = "difference"
    ADDITION = "addition"


class VideoQuality(str, Enum):
    """Output video quality presets."""
    DRAFT = "draft"         # Fast, lower quality
    STANDARD = "standard"   # Balanced
    HIGH = "high"           # High quality
    ULTRA = "ultra"         # Maximum quality (slow)


class FaceConsistencyMode(str, Enum):
    """Face consistency enforcement modes."""
    OFF = "off"
    DETECT_ONLY = "detect_only"
    WARP_FACES = "warp_faces"
    FULL_CONSISTENCY = "full_consistency"


# ============================================================
# REQUEST SCHEMAS
# ============================================================

class VideoClipRequest(BaseModel):
    """Single video clip generation request."""
    
    prompt: str = Field(..., min_length=1, max_length=2000, description="Text prompt for video")
    negative_prompt: Optional[str] = Field(None, max_length=1000, description="What to avoid")
    
    # Source media (optional)
    source_image_url: Optional[str] = Field(None, description="Reference image URL")
    source_video_url: Optional[str] = Field(None, description="Video to extend/modify")
    
    # Provider settings
    provider: VideoProvider = VideoProvider.AUTO
    duration_seconds: float = Field(5.0, ge=1.0, le=120.0, description="Target duration")
    
    # Quality settings
    width: int = Field(1920, ge=256, le=4096)
    height: int = Field(1080, ge=256, le=4096)
    fps: int = Field(24, ge=15, le=60)
    quality: VideoQuality = VideoQuality.STANDARD
    
    # Advanced
    seed: int = Field(-1, description="-1 for random")
    cfg_scale: float = Field(7.0, ge=1.0, le=20.0, description="Guidance scale")
    motion_strength: float = Field(0.5, ge=0.0, le=1.0, description="Amount of motion")
    
    class Config:
        use_enum_values = True


class ChainedVideoRequest(BaseModel):
    """Multi-clip chained video generation request."""
    
    clips: list[VideoClipRequest] = Field(..., min_items=1, max_items=50)
    
    # Transition settings
    transition_type: TransitionType = TransitionType.FADE
    transition_duration: float = Field(1.0, ge=0.1, le=5.0, description="Transition duration in seconds")
    
    # Face consistency
    face_consistency_mode: FaceConsistencyMode = FaceConsistencyMode.OFF
    reference_face_url: Optional[str] = Field(None, description="Reference face image for consistency")
    
    # Output settings
    output_width: int = Field(1920, ge=256, le=4096)
    output_height: int = Field(1080, ge=256, le=4096)
    output_fps: int = Field(24, ge=15, le=60)
    output_quality: VideoQuality = VideoQuality.STANDARD
    
    # Audio
    add_audio_url: Optional[str] = Field(None, description="Background audio URL")
    audio_volume: float = Field(1.0, ge=0.0, le=2.0)
    
    class Config:
        use_enum_values = True


class ExtendVideoRequest(BaseModel):
    """Extend an existing video with AI generation."""
    
    source_video_url: str = Field(..., description="URL of video to extend")
    extension_prompt: str = Field(..., min_length=1, max_length=2000)
    
    # Extension settings
    extend_seconds: float = Field(5.0, ge=1.0, le=30.0)
    extend_direction: str = Field("forward", pattern="^(forward|backward|both)$")
    
    # Provider
    provider: VideoProvider = VideoProvider.AUTO
    
    class Config:
        use_enum_values = True


class BlendVideosRequest(BaseModel):
    """Blend two videos together."""
    
    video1_url: str = Field(..., description="First video URL")
    video2_url: str = Field(..., description="Second video URL")
    
    blend_mode: BlendMode = BlendMode.OVERLAY
    blend_strength: float = Field(0.5, ge=0.0, le=1.0)
    
    class Config:
        use_enum_values = True


class MorphVideoRequest(BaseModel):
    """Create morphing effect between two frames/images."""
    
    start_frame_url: str = Field(..., description="Starting frame URL")
    end_frame_url: str = Field(..., description="Ending frame URL")
    
    duration_seconds: float = Field(3.0, ge=1.0, le=30.0)
    interpolation_frames: int = Field(60, ge=10, le=300)
    
    class Config:
        use_enum_values = True


class FaceDetectionRequest(BaseModel):
    """Detect faces in an image using MediaPipe."""
    
    image_url: str = Field(..., description="Image URL for face detection")
    max_faces: int = Field(10, ge=1, le=50)
    include_landmarks: bool = Field(True, description="Include 468-point landmarks")
    
    class Config:
        use_enum_values = True


class SwarmVideoRequest(BaseModel):
    """Parallel batch video generation using swarm pipeline."""
    
    prompts: list[str] = Field(..., min_items=1, max_items=100)
    
    # Common settings for all
    provider: VideoProvider = VideoProvider.AUTO
    duration_seconds: float = Field(5.0, ge=1.0, le=30.0)
    width: int = Field(1920, ge=256, le=4096)
    height: int = Field(1080, ge=256, le=4096)
    
    # Parallelism
    max_concurrent: int = Field(10, ge=1, le=50)
    
    class Config:
        use_enum_values = True


# ============================================================
# RESPONSE SCHEMAS
# ============================================================

class VideoClipResult(BaseModel):
    """Result for a single video clip."""
    
    clip_id: str
    video_url: str
    thumbnail_url: Optional[str] = None
    
    provider: str
    duration_seconds: float
    width: int
    height: int
    fps: int
    
    prompt: str
    seed: int
    
    generation_time_seconds: float
    cost_estimate: Optional[float] = None
    
    created_at: datetime


class VideoClipResponse(BaseModel):
    """API response for single clip generation."""
    
    job_id: str
    status: str
    message: str = "Video generation queued"
    estimated_time_seconds: Optional[int] = None
    
    # Immediate result (if using sync generation)
    result: Optional[VideoClipResult] = None


class ChainedVideoResult(BaseModel):
    """Result for chained video generation."""
    
    chain_id: str
    final_video_url: str
    thumbnail_url: Optional[str] = None
    
    # Individual clips
    clips: list[VideoClipResult]
    
    # Final video stats
    total_duration_seconds: float
    total_clips: int
    transition_type: str
    
    # Cost tracking
    total_generation_time_seconds: float
    total_cost_estimate: Optional[float] = None
    
    created_at: datetime


class ChainedVideoResponse(BaseModel):
    """API response for chained video generation."""
    
    job_id: str
    status: str
    message: str = "Chained video generation queued"
    estimated_time_seconds: Optional[int] = None
    
    result: Optional[ChainedVideoResult] = None


class ExtendVideoResult(BaseModel):
    """Result for video extension."""
    
    extended_video_url: str
    original_duration: float
    extended_duration: float
    total_duration: float
    
    provider: str
    generation_time_seconds: float


class ExtendVideoResponse(BaseModel):
    """API response for video extension."""
    
    job_id: str
    status: str
    message: str = "Video extension queued"
    result: Optional[ExtendVideoResult] = None


class BlendVideoResult(BaseModel):
    """Result for video blending."""
    
    blended_video_url: str
    duration_seconds: float
    blend_mode: str
    
    processing_time_seconds: float


class BlendVideoResponse(BaseModel):
    """API response for video blending."""
    
    job_id: str
    status: str
    message: str = "Video blending queued"
    result: Optional[BlendVideoResult] = None


class MorphVideoResult(BaseModel):
    """Result for morphing effect."""
    
    morphed_video_url: str
    duration_seconds: float
    total_frames: int
    
    processing_time_seconds: float


class MorphVideoResponse(BaseModel):
    """API response for morphing."""
    
    job_id: str
    status: str
    message: str = "Morph generation queued"
    result: Optional[MorphVideoResult] = None


class FaceLandmark(BaseModel):
    """Single face landmark point."""
    
    x: float
    y: float
    z: Optional[float] = None


class DetectedFace(BaseModel):
    """Detected face with landmarks."""
    
    face_id: int
    bounding_box: dict[str, int]  # x, y, width, height
    confidence: float
    
    # 468 MediaPipe landmarks (if requested)
    landmarks: Optional[list[FaceLandmark]] = None
    
    # Derived attributes
    face_center: dict[str, float]
    face_angle: Optional[float] = None


class FaceDetectionResult(BaseModel):
    """Result for face detection."""
    
    image_url: str
    faces_detected: int
    faces: list[DetectedFace]
    
    processing_time_seconds: float


class FaceDetectionResponse(BaseModel):
    """API response for face detection."""
    
    success: bool
    result: Optional[FaceDetectionResult] = None
    error: Optional[str] = None


class SwarmVideoResult(BaseModel):
    """Result for swarm batch generation."""
    
    swarm_id: str
    videos: list[VideoClipResult]
    
    total_requested: int
    total_completed: int
    total_failed: int
    
    total_generation_time_seconds: float
    total_cost_estimate: Optional[float] = None


class SwarmVideoResponse(BaseModel):
    """API response for swarm generation."""
    
    job_id: str
    status: str
    message: str = "Swarm video generation queued"
    estimated_time_seconds: Optional[int] = None
    
    result: Optional[SwarmVideoResult] = None


# ============================================================
# PROVIDER STATUS SCHEMAS
# ============================================================

class ProviderCapabilities(BaseModel):
    """Capabilities of a video provider."""
    
    provider: str
    max_duration_seconds: int
    max_resolution: str
    supports_image_to_video: bool
    supports_video_extension: bool
    supports_audio: bool
    api_cost_per_second: Optional[float] = None
    average_generation_time_seconds: int


class ProviderStatus(BaseModel):
    """Status of a video provider."""
    
    provider: str
    available: bool
    queue_length: int
    average_wait_seconds: int
    health_score: float = Field(ge=0.0, le=1.0)
    
    capabilities: ProviderCapabilities


class AIVideoProvidersResponse(BaseModel):
    """Response with all provider statuses."""
    
    providers: list[ProviderStatus]
    recommended_provider: str
    total_available: int


# ============================================================
# COST TRACKING SCHEMAS
# ============================================================

class VideoGenerationCost(BaseModel):
    """Cost breakdown for video generation."""
    
    provider: str
    duration_seconds: float
    resolution: str
    
    compute_cost: float
    api_cost: float
    storage_cost: float
    total_cost: float
    
    currency: str = "USD"


class MonthlyUsageResponse(BaseModel):
    """Monthly usage statistics."""
    
    user_id: str
    month: str  # YYYY-MM
    
    # Generation counts
    clips_generated: int
    chains_generated: int
    total_duration_seconds: float
    
    # Cost tracking
    total_cost: float
    cost_by_provider: dict[str, float]
    
    # Limits
    monthly_limit_seconds: float
    remaining_seconds: float
