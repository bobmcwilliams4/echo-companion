# AI Video Generation - EXPANDED MASTER GUIDE 2026
## ECHO OMEGA PRIME - Complete Reference v4.0

**Version:** 4.0 EXPANDED | **Updated:** 2026-01-19 | **Tags:** #ai-video #grok #veo #sora #ffmpeg #elevenlabs #chaining #morphing

---

# SECTION 1: INTRODUCTION & OVERVIEW

## 1.1 The AI Video Revolution (2025-2026)

The landscape of video creation has fundamentally transformed. What once required studios, cameras, and teams of professionals can now be accomplished through natural language prompts. Key milestones:

- **Early 2024:** First consumer text-to-video (Runway Gen-2, Pika)
- **Mid 2024:** OpenAI Sora preview shocks industry
- **Late 2024:** Google Veo, multiple competitors emerge
- **2025:** Chaining techniques enable long-form content
- **2026:** Production-grade pipelines, swarm-scale generation

### What This Guide Covers

| Topic | Depth | Use Case |
|-------|-------|----------|
| Basic Generation | Beginner | Quick clips, social media |
| Prompt Engineering | Intermediate | Quality control, consistency |
| Chaining/Extension | Advanced | Long-form content (5-30 min) |
| Morphing/Blending | Expert | Seamless transitions |
| Production Pipelines | Enterprise | Automated batch processing |
| Swarm Integration | ECHO PRIME | 128-agent parallel generation |

### Core Capabilities Matrix

```
┌─────────────────────────────────────────────────────────────────┐
│                    AI VIDEO GENERATION STACK                     │
├─────────────────────────────────────────────────────────────────┤
│  INPUT TYPES                                                     │
│  ├── Text Prompts ────────────▶ Natural language descriptions   │
│  ├── Reference Images ────────▶ Style/character consistency     │
│  ├── Video Clips ─────────────▶ Edit, extend, transform         │
│  └── Audio Tracks ────────────▶ Lip-sync, music visualization   │
├─────────────────────────────────────────────────────────────────┤
│  PROCESSING                                                      │
│  ├── Diffusion Models ────────▶ Iterative denoising (artistic)  │
│  ├── Transformer Models ──────▶ Attention-based (cinematic)     │
│  ├── Hybrid Approaches ───────▶ Best of both worlds             │
│  └── ControlNet/LoRA ─────────▶ Fine-grained control            │
├─────────────────────────────────────────────────────────────────┤
│  OUTPUT                                                          │
│  ├── Raw Clips (5-30s) ───────▶ Single generation               │
│  ├── Extended Videos (1-5min) ▶ Chaining techniques             │
│  ├── Long-form (5-30min) ─────▶ Multi-clip pipelines            │
│  └── Infinite Loops ──────────▶ Seamless repeating              │
└─────────────────────────────────────────────────────────────────┘
```

---

# SECTION 2: CORE CONCEPTS - DEEP DIVE

## 2.1 How AI Video Generation Works

### Diffusion Models Explained

Diffusion models work by:
1. **Forward Process:** Gradually adding noise to training videos until pure noise
2. **Reverse Process:** Learning to remove noise step-by-step to create video
3. **Conditioning:** Using text embeddings to guide the denoising toward desired content

```
Original Video → Add Noise → ... → Pure Noise
Pure Noise → Remove Noise (guided by prompt) → ... → Generated Video
```

**Key Parameters:**
- **Steps:** More steps = higher quality, slower generation (20-50 typical)
- **CFG Scale:** How closely to follow prompt (7-15 typical)
- **Seed:** Random number for reproducibility

### Transformer Models (Sora, Veo)

Transformers process video as sequences of "patches" (small image regions):
1. **Tokenization:** Video frames → spatial-temporal patches → tokens
2. **Attention:** Each token attends to all others (understands relationships)
3. **Generation:** Autoregressively predicts next tokens

**Advantages:**
- Better temporal coherence (motion makes sense)
- Longer context windows (more consistent over time)
- Better understanding of physics and causality

## 2.2 Generation Parameters Deep Dive

### Resolution Options

| Resolution | Aspect Ratio | Use Case | Generation Time |
|------------|--------------|----------|-----------------|
| 512x512 | 1:1 | Testing, thumbnails | ~30s |
| 768x432 | 16:9 | Draft quality | ~45s |
| 1024x576 | 16:9 | Standard quality | ~1min |
| 1280x720 | 16:9 | HD production | ~2min |
| 1920x1080 | 16:9 | Full HD | ~3-5min |
| 576x1024 | 9:16 | Mobile/TikTok | ~1min |
| 3840x2160 | 16:9 | 4K (limited tools) | ~10min+ |

### Frame Rates

```python
# Common frame rates and their uses
FRAME_RATES = {
    24: "Cinematic (film look)",
    25: "PAL broadcast",
    30: "NTSC broadcast, web standard",
    48: "High frame rate cinema (Hobbit style)",
    60: "Smooth motion, gaming, sports",
    120: "Slow motion source (plays back at 24/30 for 4-5x slowmo)"
}
```

### Duration vs Quality Tradeoffs

```
Duration    Quality     Generation Time    Best Use
─────────────────────────────────────────────────────
2-4s        Excellent   30s-1min          Loops, GIFs
5-8s        Very Good   1-2min            Short clips
8-12s       Good        2-3min            Standard content
12-20s      Fair        3-5min            Extended scenes
20-30s      Variable    5-10min           Long takes (careful prompting)
```

## 2.3 Understanding Consistency

### The Consistency Challenge

AI video suffers from:
- **Temporal flickering:** Objects/colors change frame-to-frame
- **Character drift:** People's faces/clothes change
- **Physics violations:** Objects move impossibly
- **Style inconsistency:** Lighting/mood shifts unexpectedly

### Solutions

**1. Seed Locking:**
```python
# Same seed = same "random" choices = more consistency
generation_params = {
    "prompt": "A woman walking through a garden",
    "seed": 42,  # Lock this for consistency
    "steps": 30,
    "cfg_scale": 12
}
```

**2. Reference Images:**
```python
# Use character sheet as reference
params = {
    "prompt": "The woman from the reference continues walking",
    "reference_image": "character_sheet.png",
    "reference_strength": 0.8  # How much to match reference
}
```

**3. Consistency Keywords:**
```
Add to every prompt:
- "consistent lighting throughout"
- "same character appearance as previous"
- "continuous smooth motion"
- "matching color grading"
- "photorealistic, no style changes"
```

**4. LoRA/Fine-tuning:**
```python
# Custom trained model on specific character/style
params = {
    "prompt": "MyCharacter walks through city",
    "lora": "my_character_v2.safetensors",
    "lora_strength": 0.85
}
```



---

# SECTION 3: TOOLS & PLATFORMS - COMPREHENSIVE BREAKDOWN

## 3.1 Grok Imagine (Kie.ai)

### Overview
Grok's video generation integrated with X (Twitter) ecosystem. Fast, API-friendly, excellent for chaining.

### Capabilities
- **Max Duration:** 15 seconds per generation
- **Resolution:** Up to 1080p
- **API:** Full REST API available
- **Chaining:** Native support for continuation
- **Cost:** ~$0.10 per clip

### API Integration

```python
import requests
import time
from pathlib import Path

class GrokVideoAPI:
    """Complete Grok Imagine API wrapper"""
    
    BASE_URL = "https://api.x.ai/v1/video"
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def generate(self, 
                 prompt: str,
                 duration: int = 10,
                 aspect_ratio: str = "16:9",
                 style: str = "cinematic",
                 reference_image: str = None,
                 seed: int = None) -> dict:
        """
        Generate a video clip.
        
        Args:
            prompt: Text description of desired video
            duration: Length in seconds (max 15)
            aspect_ratio: "16:9", "9:16", "1:1"
            style: "cinematic", "animated", "realistic", "artistic"
            reference_image: Base64 or URL for style/continuation
            seed: For reproducibility
        
        Returns:
            dict with job_id, status, video_url when complete
        """
        payload = {
            "prompt": prompt,
            "duration": min(duration, 15),
            "aspect_ratio": aspect_ratio,
            "style": style
        }
        
        if reference_image:
            payload["reference_image"] = reference_image
        if seed:
            payload["seed"] = seed
        
        # Start generation
        response = requests.post(
            f"{self.BASE_URL}/generate",
            json=payload,
            headers=self.headers
        )
        response.raise_for_status()
        job = response.json()
        
        # Poll for completion
        return self._wait_for_completion(job["job_id"])
    
    def _wait_for_completion(self, job_id: str, timeout: int = 300) -> dict:
        """Poll until video is ready"""
        start = time.time()
        
        while time.time() - start < timeout:
            response = requests.get(
                f"{self.BASE_URL}/status/{job_id}",
                headers=self.headers
            )
            result = response.json()
            
            if result["status"] == "completed":
                return result
            elif result["status"] == "failed":
                raise Exception(f"Generation failed: {result.get('error')}")
            
            time.sleep(5)
        
        raise TimeoutError(f"Generation timed out after {timeout}s")
    
    def extend(self, video_url: str, prompt: str, duration: int = 7) -> dict:
        """Extend an existing video"""
        payload = {
            "source_video": video_url,
            "prompt": f"Continue seamlessly: {prompt}",
            "duration": duration,
            "mode": "extend"
        }
        
        response = requests.post(
            f"{self.BASE_URL}/extend",
            json=payload,
            headers=self.headers
        )
        response.raise_for_status()
        return self._wait_for_completion(response.json()["job_id"])
    
    def download(self, video_url: str, output_path: str) -> str:
        """Download generated video"""
        response = requests.get(video_url, stream=True)
        response.raise_for_status()
        
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        return output_path


# Usage Example
grok = GrokVideoAPI("your_api_key")

# Generate initial clip
result = grok.generate(
    prompt="Drone shot over futuristic city at sunset, neon lights reflecting on glass buildings",
    duration=10,
    style="cinematic",
    seed=42
)
print(f"Video URL: {result['video_url']}")

# Extend the video
extended = grok.extend(
    video_url=result['video_url'],
    prompt="Camera descends into the streets, crowds of people walking",
    duration=7
)
print(f"Extended URL: {extended['video_url']}")
```

### Best Practices for Grok
1. **Seed consistency:** Always use same seed for related clips
2. **Style keyword:** Include "cinematic" or "photorealistic" for best quality
3. **Chaining prep:** End prompts with motion leading to next scene
4. **Batch generation:** Queue multiple jobs, poll in parallel

---

## 3.2 Google Veo 3.1

### Overview
Google's flagship video generation model. Exceptional quality, native multi-shot support, integrated audio.

### Capabilities
- **Max Duration:** 30 seconds (longest native generation)
- **Resolution:** 1080p standard, 4K in preview
- **Audio:** Native audio generation (ambient, music, effects)
- **Multi-shot:** JSON scene definitions for complex videos

### Multi-Scene JSON Format

```json
{
  "video_request": {
    "output_settings": {
      "resolution": "1920x1080",
      "fps": 24,
      "codec": "h264",
      "quality": "high"
    },
    "global_style": {
      "aesthetic": "cinematic",
      "color_grading": "teal_and_orange",
      "lighting": "golden_hour"
    },
    "scenes": [
      {
        "id": "scene_1",
        "duration_seconds": 5,
        "prompt": "Wide establishing shot of a medieval castle on a cliff, morning mist, epic scale",
        "camera": {
          "type": "static",
          "angle": "low_angle"
        },
        "audio": {
          "ambient": "wind, distant birds",
          "music_mood": "mysterious"
        }
      },
      {
        "id": "scene_2", 
        "duration_seconds": 5,
        "prompt": "Slow zoom toward castle gates, guards standing watch",
        "camera": {
          "type": "dolly_in",
          "speed": "slow"
        },
        "transition_from_previous": {
          "type": "crossfade",
          "duration": 0.5
        }
      },
      {
        "id": "scene_3",
        "duration_seconds": 8,
        "prompt": "Inside castle courtyard, knights training with swords, servants walking",
        "camera": {
          "type": "tracking",
          "subject": "follow main knight"
        },
        "transition_from_previous": {
          "type": "cut"
        }
      },
      {
        "id": "scene_4",
        "duration_seconds": 7,
        "prompt": "Close-up of knight's face removing helmet, determined expression",
        "camera": {
          "type": "static",
          "angle": "eye_level"
        },
        "character_reference": "knight_from_scene_3"
      },
      {
        "id": "scene_5",
        "duration_seconds": 5,
        "prompt": "Pull back to reveal entire army assembling behind the knight",
        "camera": {
          "type": "crane_up_and_back",
          "speed": "medium"
        },
        "audio": {
          "ambient": "armor clanking, horses",
          "music_mood": "epic_building"
        }
      }
    ],
    "consistency_settings": {
      "character_consistency": "high",
      "style_consistency": "strict",
      "lighting_continuity": true
    }
  }
}
```

### Python Integration

```python
import google.generativeai as genai
from google.generativeai.types import VideoGenerationConfig

class VeoVideoGenerator:
    """Google Veo 3.1 video generation wrapper"""
    
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('veo-3.1')
    
    def generate_simple(self, prompt: str, duration: int = 10) -> str:
        """Simple text-to-video generation"""
        config = VideoGenerationConfig(
            duration_seconds=duration,
            aspect_ratio="16:9",
            resolution="1080p"
        )
        
        response = self.model.generate_video(
            prompt=prompt,
            generation_config=config
        )
        
        return response.video_url
    
    def generate_multi_scene(self, scene_config: dict) -> str:
        """Generate video from multi-scene JSON"""
        response = self.model.generate_video(
            structured_prompt=scene_config
        )
        
        return response.video_url
    
    def generate_with_audio(self, prompt: str, 
                           audio_prompt: str = None,
                           music_style: str = "cinematic") -> str:
        """Generate video with synchronized audio"""
        config = VideoGenerationConfig(
            duration_seconds=15,
            audio_generation=True,
            audio_prompt=audio_prompt or "ambient sounds matching the scene",
            music_style=music_style
        )
        
        response = self.model.generate_video(
            prompt=prompt,
            generation_config=config
        )
        
        return response.video_url


# Usage
veo = VeoVideoGenerator("your_api_key")

# Simple generation
video_url = veo.generate_simple(
    "A serene Japanese garden with cherry blossoms falling, koi pond, zen atmosphere",
    duration=20
)

# Multi-scene with audio
scene_config = {
    "scenes": [
        {"duration": 8, "prompt": "Space station orbiting Earth", "camera": "slow_pan"},
        {"duration": 7, "prompt": "Astronaut floating inside station", "camera": "follow"},
        {"duration": 10, "prompt": "View of Earth through window, sunrise", "camera": "static"}
    ],
    "audio": {"style": "ambient_electronic", "mood": "wonder"}
}
video_url = veo.generate_multi_scene(scene_config)
```

---

## 3.3 OpenAI Sora 2

### Overview
Industry-leading cinematic quality. Exceptional physics understanding, perfect loops, long coherent shots.

### Capabilities
- **Max Duration:** 20 seconds (standard), 60 seconds (preview)
- **Resolution:** Up to 4K
- **Loops:** Perfect seamless looping
- **Physics:** Best-in-class realistic motion

### Unique Features

**1. Perfect Loops:**
```python
# Request a perfect loop
params = {
    "prompt": "Campfire flames dancing, sparks rising into night sky",
    "duration": 10,
    "loop": True,  # Ensures end matches beginning
    "loop_crossfade": 0.5  # Seconds of blend at loop point
}
```

**2. Inpainting (Edit regions):**
```python
# Edit specific region of existing video
params = {
    "source_video": "original.mp4",
    "mask": "mask.png",  # White = edit, Black = keep
    "prompt": "Replace the car with a motorcycle",
    "preserve_motion": True
}
```

**3. Storyboard Mode:**
```python
# Multiple keyframes guide the generation
params = {
    "keyframes": [
        {"time": 0, "image": "start_frame.png", "prompt": "Woman standing in rain"},
        {"time": 10, "image": "mid_frame.png", "prompt": "She opens umbrella"},
        {"time": 20, "image": "end_frame.png", "prompt": "She walks away smiling"}
    ],
    "interpolation": "smooth",
    "style": "cinematic"
}
```



---

## 3.4 Additional Tools Comparison

### Runway Gen-3 Alpha

```python
import runwayml

class RunwayGenerator:
    def __init__(self, api_key: str):
        self.client = runwayml.Client(api_key=api_key)
    
    def generate(self, prompt: str, duration: int = 10) -> str:
        task = self.client.video.generate(
            prompt=prompt,
            duration=duration,
            ratio="16:9"
        )
        task.wait()
        return task.result.url
    
    def motion_brush(self, image: str, motion_map: str, prompt: str) -> str:
        """Control motion with brush strokes"""
        task = self.client.video.generate(
            image=image,
            motion_brush=motion_map,  # PNG with motion vectors
            prompt=prompt
        )
        task.wait()
        return task.result.url
```

**Motion Brush Explained:**
- Paint direction arrows on image
- Arrow color = direction (red=right, blue=left, etc.)
- Arrow intensity = speed
- Allows precise control over what moves and how

### Nano Banana (Free Tier)

```python
import requests

class NanaBananaAPI:
    """Free tier video generation"""
    
    BASE_URL = "https://api.nanabanana.ai/v1"
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key  # Optional for free tier
        self.headers = {"X-API-Key": api_key} if api_key else {}
    
    def generate_free(self, prompt: str) -> str:
        """Free generation (limited to 5/day, 720p, 8s)"""
        response = requests.post(
            f"{self.BASE_URL}/generate/free",
            json={"prompt": prompt, "duration": 8},
            headers=self.headers
        )
        return response.json()["video_url"]
    
    def generate_premium(self, prompt: str, duration: int = 30, 
                         resolution: str = "4k") -> str:
        """Premium generation"""
        response = requests.post(
            f"{self.BASE_URL}/generate",
            json={
                "prompt": prompt,
                "duration": duration,
                "resolution": resolution,
                "enhance": True
            },
            headers=self.headers
        )
        return response.json()["video_url"]
```

### Higgsfield (Professional Control)

```python
class HiggsfieldPro:
    """Professional camera and motion control"""
    
    def generate_with_camera(self, prompt: str, camera_config: dict) -> str:
        """
        camera_config example:
        {
            "movement": "dolly_zoom",
            "start_fov": 50,
            "end_fov": 20,
            "path": [[0,0,0], [0,0,5], [0,0,10]],  # XYZ coordinates
            "rotation": [0, 0, 0],  # Pitch, yaw, roll
            "easing": "ease_in_out"
        }
        """
        pass
```

### InVideo AI (Long-form Automation)

```python
class InVideoWorkflow:
    """Automated long-form video creation"""
    
    def create_from_script(self, script: str, style: str = "documentary") -> str:
        """
        Script format:
        ---
        SCENE 1: Introduction
        NARRATION: "Welcome to our story..."
        VISUAL: Wide shot of cityscape
        DURATION: 10s
        ---
        SCENE 2: Main content
        ...
        """
        workflow = {
            "script": script,
            "style": style,
            "auto_music": True,
            "auto_transitions": True,
            "voice": "professional_male_1"
        }
        
        # InVideo parses script, generates each scene, chains automatically
        job = self.client.create_workflow(workflow)
        return job.wait().video_url
```

---

## 3.5 Tool Selection Decision Tree

```
START: What do you need?
│
├─▶ Quick prototype / Testing
│   └─▶ Nano Banana (free) or Grok ($0.10/clip)
│
├─▶ Highest quality single clip
│   ├─▶ Budget available: Sora 2
│   └─▶ Free/Lab access: Veo 3.1
│
├─▶ Long-form automated
│   └─▶ InVideo AI ($20/mo)
│
├─▶ API integration / Batch processing
│   ├─▶ Cost priority: Grok, Replicate
│   └─▶ Quality priority: Runway, Sora API
│
├─▶ Precise motion control
│   └─▶ Runway Motion Brush, Higgsfield
│
├─▶ Native audio
│   └─▶ Veo 3.1
│
└─▶ Swarm-scale production (100+ clips)
    └─▶ Replicate + Custom pipeline
```

---

# SECTION 4: PROMPT ENGINEERING - MASTERY LEVEL

## 4.1 The Anatomy of a Perfect Prompt

### Structure Breakdown

```
[SUBJECT] + [ACTION] + [SETTING] + [STYLE] + [CAMERA] + [LIGHTING] + [MOOD] + [TECHNICAL] + [CONSISTENCY]
```

**Example Breakdown:**
```
"A weathered astronaut | slowly removes her helmet | inside a damaged spaceship | 
 cinematic sci-fi aesthetic | close-up shot tracking her face | 
 dramatic rim lighting with red emergency lights | tense and mysterious mood |
 shallow depth of field, lens flare | consistent character appearance"
```

### Component Deep Dive

**SUBJECT (Who/What):**
```
WEAK: "A person"
BETTER: "A woman in her 30s"
BEST: "A weathered astronaut with short grey hair and a scar across her cheek, 
       wearing a damaged NASA spacesuit"
```

**ACTION (What happens):**
```
WEAK: "Walking"
BETTER: "Walking slowly through the forest"
BEST: "Cautiously stepping over fallen branches, occasionally glancing back 
       over her shoulder, breath visible in cold air"
```

**SETTING (Where):**
```
WEAK: "In a city"
BETTER: "In a futuristic city at night"
BEST: "In a neon-drenched cyberpunk metropolis, rain-slicked streets reflecting 
       holographic advertisements, steam rising from subway grates"
```

**STYLE (Aesthetic):**
```
Specific styles that work well:
- "in the style of Blade Runner 2049"
- "Studio Ghibli animated"
- "Christopher Nolan cinematic"
- "documentary footage"
- "vintage 1970s film grain"
- "hyperrealistic CGI"
- "oil painting come to life"
- "stop-motion claymation"
```

**CAMERA (Movement & Framing):**
```
Static:
- "locked off wide shot"
- "static close-up"
- "fixed medium shot"

Movement:
- "slow dolly in toward subject"
- "smooth tracking shot following character left to right"
- "360 degree orbit around subject"
- "crane shot rising from ground level"
- "handheld documentary style"
- "drone aerial descending"
- "push in with zoom out (vertigo effect)"

Framing:
- "extreme close-up on eyes"
- "medium shot from waist up"
- "wide establishing shot"
- "over-the-shoulder view"
- "bird's eye view looking straight down"
- "worm's eye view looking up"
```

**LIGHTING:**
```
Natural:
- "golden hour sunlight"
- "overcast soft diffused light"
- "harsh midday sun"
- "moonlit night"
- "sunrise/sunset silhouette"

Artificial:
- "neon signs illuminating face"
- "single spotlight from above"
- "dramatic rim lighting"
- "three-point studio lighting"
- "flickering candlelight"
- "strobe/flash effects"

Color:
- "warm orange tones"
- "cool blue color grade"
- "teal and orange contrast"
- "desaturated muted colors"
- "high contrast black and white"
```

## 4.2 Advanced Prompt Patterns

### The Narrative Arc Pattern
```
SETUP: "OPENING: Peaceful morning in small town, birds chirping"
BUILD: "TENSION: Dark clouds gathering on horizon, wind picking up"
CLIMAX: "PEAK: Lightning strikes the old church tower"
RESOLVE: "AFTERMATH: Rain subsides, rainbow appears"
```

### The Contrast Pattern
```
"Juxtaposition of ancient Roman ruins against modern city skyline,
 crumbling marble columns in foreground, glass skyscrapers in background,
 sunset bridging old and new worlds"
```

### The Sensory Pattern
```
"VISUAL: Cherry blossom petals floating
 MOTION: Gentle swirling in spring breeze
 TEXTURE: Soft pink against deep blue sky
 DEPTH: Some petals sharp in foreground, others soft bokeh background
 FEELING: Peaceful, transient, bittersweet"
```

### The Reference Pattern
```
"In the visual style of [REFERENCE], featuring [SUBJECT] doing [ACTION],
 shot as if directed by [DIRECTOR], with cinematography like [FILM],
 color grading similar to [EXAMPLE]"

Example:
"In the visual style of a Wes Anderson film, featuring a family of foxes 
 having tea in their burrow, shot with symmetrical framing, pastel color 
 palette, whimsical yet melancholic mood"
```

## 4.3 Negative Prompting

### What to Exclude
```python
NEGATIVE_PROMPTS = {
    "quality": "blurry, low resolution, pixelated, jpeg artifacts, watermark",
    "anatomy": "deformed, extra limbs, missing fingers, distorted face",
    "style": "cartoon (when wanting realistic), anime (when wanting live action)",
    "technical": "frame skip, temporal flicker, inconsistent lighting",
    "content": "text, logos, UI elements, split screen"
}

# Combined negative prompt
negative = ", ".join([
    "blurry, low quality, watermark",
    "deformed anatomy, extra fingers",
    "flickering, frame skip",
    "text overlays, logos"
])
```

## 4.4 Prompt Templates by Use Case

### Product Commercial
```
TEMPLATE = """
Hero shot of [PRODUCT] rotating slowly on [SURFACE],
[LIGHTING_STYLE] lighting emphasizing [FEATURE],
clean [COLOR] background, subtle reflections,
premium advertising photography style,
shallow depth of field, [CAMERA_MOVEMENT],
aspirational lifestyle mood
"""

EXAMPLE = """
Hero shot of a luxury watch rotating slowly on black marble,
dramatic side lighting emphasizing the sapphire crystal face,
clean dark grey background, subtle reflections,
premium advertising photography style,
shallow depth of field, slow 360 degree orbit,
aspirational luxury mood
"""
```

### Music Video
```
TEMPLATE = """
[ARTIST_DESCRIPTION] performing [ACTION] in [SETTING],
[VISUAL_STYLE] aesthetic with [COLOR_SCHEME] color grading,
dynamic camera work: [CAMERA_MOVEMENTS],
[LIGHTING_EFFECTS], rhythm-synced visual elements,
[MOOD] energy, MTV/concert quality production
"""
```

### Documentary
```
TEMPLATE = """
[ARCHIVAL/MODERN] footage of [SUBJECT] in [LOCATION],
documentary realism, observational camera style,
natural lighting, [FILM_STOCK] film grain,
historical accuracy, authentic period details,
Ken Burns effect on still images,
informative yet emotionally engaging
"""
```

### Horror/Thriller
```
TEMPLATE = """
[CHARACTER] [ACTION] in [CREEPY_SETTING],
unsettling atmosphere, something wrong in the frame,
low key lighting with deep shadows,
slow creeping camera movement,
desaturated cold color palette,
building dread, [SPECIFIC_HORROR_ELEMENT] barely visible,
psychological horror style
"""
```



---

# SECTION 5: VIDEO EXTENSION TECHNIQUES - COMPLETE GUIDE

## 5.1 Understanding Extension Methods

### Method Comparison

| Method | Quality | Control | Complexity | Best For |
|--------|---------|---------|------------|----------|
| Built-in Extend | High | Medium | Low | Quick extensions |
| Last-Frame Input | Medium | High | Medium | Custom continuations |
| Overlap Blending | High | High | High | Seamless long-form |
| Temporal Outpainting | Very High | Low | Medium | Research/experimental |

## 5.2 Built-in Platform Extension

### Grok Extend

```python
class GrokExtender:
    """Native extension using Grok's API"""
    
    def extend_video(self, original_url: str, continuation_prompt: str,
                     extension_seconds: int = 7) -> str:
        """
        Extend existing video with new content.
        
        The AI analyzes the last frames and continues seamlessly.
        """
        response = requests.post(
            "https://api.grok.ai/v1/video/extend",
            json={
                "source_video": original_url,
                "prompt": continuation_prompt,
                "duration": extension_seconds,
                "seamless_mode": True,
                "match_style": True,
                "match_lighting": True
            },
            headers=self.headers
        )
        
        job = response.json()
        return self._wait_for_completion(job["job_id"])
    
    def chain_extend(self, initial_url: str, prompts: list[str],
                     seconds_each: int = 7) -> str:
        """Chain multiple extensions"""
        current_url = initial_url
        
        for i, prompt in enumerate(prompts):
            print(f"Extending {i+1}/{len(prompts)}: {prompt[:50]}...")
            result = self.extend_video(current_url, prompt, seconds_each)
            current_url = result["video_url"]
        
        return current_url
```

### Veo Flow Extension

```python
class VeoExtender:
    """Google Veo native extension"""
    
    def extend_with_flow(self, video_path: str, scenes: list[dict]) -> str:
        """
        Veo's "Flow" feature for guided extension.
        
        scenes = [
            {"prompt": "continuation description", "duration": 5},
            {"prompt": "next scene", "duration": 8},
        ]
        """
        # Upload original
        upload_result = self.client.upload_video(video_path)
        
        # Create flow
        flow_config = {
            "source_video_id": upload_result["video_id"],
            "extension_scenes": scenes,
            "transition_style": "seamless",
            "maintain_consistency": True
        }
        
        job = self.client.create_flow(flow_config)
        return job.wait().video_url
```

## 5.3 Last-Frame Continuation Method

### Complete Implementation

```python
import cv2
import numpy as np
from pathlib import Path
import base64

class LastFrameContinuation:
    """
    Extract last frame(s) from video and use as reference for next generation.
    Provides maximum control over continuation.
    """
    
    def __init__(self, video_api):
        self.api = video_api
    
    def extract_last_frames(self, video_path: str, num_frames: int = 1) -> list[np.ndarray]:
        """Extract last N frames from video"""
        cap = cv2.VideoCapture(video_path)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        frames = []
        for i in range(num_frames):
            frame_idx = total_frames - num_frames + i
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            ret, frame = cap.read()
            if ret:
                frames.append(frame)
        
        cap.release()
        return frames
    
    def analyze_last_frame(self, frame: np.ndarray) -> dict:
        """Analyze frame for continuation hints"""
        analysis = {}
        
        # Dominant colors
        pixels = frame.reshape(-1, 3)
        from sklearn.cluster import KMeans
        kmeans = KMeans(n_clusters=5, random_state=42)
        kmeans.fit(pixels)
        analysis["dominant_colors"] = kmeans.cluster_centers_.astype(int).tolist()
        
        # Brightness
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        analysis["brightness"] = float(np.mean(gray))
        
        # Edge density (scene complexity)
        edges = cv2.Canny(gray, 50, 150)
        analysis["complexity"] = float(np.sum(edges > 0) / edges.size)
        
        # Motion blur detection
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        analysis["sharpness"] = float(laplacian_var)
        
        return analysis
    
    def frame_to_base64(self, frame: np.ndarray) -> str:
        """Convert frame to base64 for API upload"""
        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
        return base64.b64encode(buffer).decode('utf-8')
    
    def generate_continuation_prompt(self, original_prompt: str, 
                                     frame_analysis: dict) -> str:
        """Generate optimized continuation prompt"""
        # Adjust prompt based on analysis
        additions = []
        
        if frame_analysis["brightness"] < 80:
            additions.append("dark/low light scene")
        elif frame_analysis["brightness"] > 180:
            additions.append("bright/high key lighting")
        
        if frame_analysis["complexity"] > 0.1:
            additions.append("detailed busy scene")
        
        continuation = f"Continue seamlessly from reference frame: {original_prompt}"
        if additions:
            continuation += f" ({', '.join(additions)})"
        
        return continuation
    
    def continue_video(self, video_path: str, next_prompt: str,
                       duration: int = 10) -> str:
        """
        Full continuation pipeline:
        1. Extract last frame
        2. Analyze for consistency
        3. Generate optimized prompt
        4. Generate next clip with reference
        """
        # Extract and analyze
        frames = self.extract_last_frames(video_path, 1)
        last_frame = frames[0]
        analysis = self.analyze_last_frame(last_frame)
        
        # Prepare reference
        reference_b64 = self.frame_to_base64(last_frame)
        
        # Optimize prompt
        optimized_prompt = self.generate_continuation_prompt(next_prompt, analysis)
        
        # Generate
        result = self.api.generate(
            prompt=optimized_prompt,
            reference_image=f"data:image/jpeg;base64,{reference_b64}",
            reference_strength=0.85,
            duration=duration
        )
        
        return result["video_url"]


# Usage
continuer = LastFrameContinuation(grok_api)

# Generate continuation
next_url = continuer.continue_video(
    video_path="clip_001.mp4",
    next_prompt="The camera continues forward through the door",
    duration=10
)
```

## 5.4 Overlap Blending Method

### Theory
Generate clips with intentional overlap (last 1-2 seconds match first 1-2 seconds of next), then blend.

```
Clip 1: ━━━━━━━━━━╸      (ends with action X)
Clip 2:          ╺━━━━━━━━━━  (starts with action X)
                ╲_______╱
                 Overlap
                 (blend)
Result: ━━━━━━━━━━━━━━━━━━━  (seamless)
```

### Implementation

```python
class OverlapBlender:
    """Generate overlapping clips and blend seamlessly"""
    
    def __init__(self, api, overlap_seconds: float = 1.5):
        self.api = api
        self.overlap = overlap_seconds
    
    def generate_with_overlap(self, prompts: list[str], 
                              base_duration: int = 10) -> list[str]:
        """
        Generate clips with overlapping content.
        Each clip's end should match next clip's beginning.
        """
        clips = []
        
        for i, prompt in enumerate(prompts):
            if i == 0:
                # First clip - normal generation
                clip = self.api.generate(prompt=prompt, duration=base_duration)
            else:
                # Subsequent clips - start with overlap content
                overlap_prompt = f"""
                [OVERLAP START - match ending of previous clip]
                {prompts[i-1]} (final moments)
                [TRANSITION TO]
                {prompt} (new content)
                """
                clip = self.api.generate(
                    prompt=overlap_prompt,
                    duration=base_duration + self.overlap,
                    reference_image=self.extract_last_frame(clips[-1])
                )
            
            clips.append(clip["video_url"])
        
        return clips
    
    def blend_clips(self, clips: list[str], output_path: str) -> str:
        """Blend overlapping clips with crossfade"""
        # Download all clips
        local_clips = []
        for i, url in enumerate(clips):
            local_path = f"/tmp/clip_{i:03d}.mp4"
            self.download(url, local_path)
            local_clips.append(local_path)
        
        # Build FFmpeg filter for crossfades
        filter_parts = []
        
        for i in range(len(local_clips) - 1):
            # Calculate offset (clip duration minus overlap)
            clip_duration = self.get_duration(local_clips[i])
            offset = clip_duration - self.overlap
            
            if i == 0:
                filter_parts.append(
                    f"[0:v][1:v]xfade=transition=fade:duration={self.overlap}:offset={offset}[v1]"
                )
            else:
                filter_parts.append(
                    f"[v{i}][{i+1}:v]xfade=transition=fade:duration={self.overlap}:offset={offset}[v{i+1}]"
                )
        
        # Build command
        inputs = " ".join([f'-i "{p}"' for p in local_clips])
        filter_complex = ";".join(filter_parts)
        final_output = f"[v{len(local_clips)-1}]"
        
        cmd = f'ffmpeg {inputs} -filter_complex "{filter_complex}" -map "{final_output}" "{output_path}"'
        os.system(cmd)
        
        return output_path
```

---

# SECTION 6: SEAMLESS CHAINING - 30+ CLIPS

## 6.1 Architecture for Long-Form Content

### Pipeline Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    LONG-FORM VIDEO GENERATION PIPELINE                   │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│   1. SCRIPT/STORYBOARD                                                   │
│      │                                                                   │
│      ▼                                                                   │
│   2. SCENE DECOMPOSITION                                                 │
│      ├── Scene 1 (10s) ──▶ Prompt 1 + Style Guide                       │
│      ├── Scene 2 (10s) ──▶ Prompt 2 + Continuation Hints                │
│      ├── Scene 3 (10s) ──▶ Prompt 3 + Continuation Hints                │
│      └── ... (up to 30 scenes)                                          │
│      │                                                                   │
│      ▼                                                                   │
│   3. PARALLEL GENERATION (Swarm)                                         │
│      ├── Worker 1: Scenes 1-5                                           │
│      ├── Worker 2: Scenes 6-10                                          │
│      ├── Worker 3: Scenes 11-15                                         │
│      └── ...                                                            │
│      │                                                                   │
│      ▼                                                                   │
│   4. CONSISTENCY CHECK                                                   │
│      ├── Color grading match                                            │
│      ├── Character consistency                                          │
│      └── Motion continuity                                              │
│      │                                                                   │
│      ▼                                                                   │
│   5. SEQUENTIAL REFINEMENT                                               │
│      ├── Regenerate inconsistent clips                                  │
│      └── Adjust transitions                                             │
│      │                                                                   │
│      ▼                                                                   │
│   6. STITCHING & POST                                                    │
│      ├── FFmpeg concatenation                                           │
│      ├── Transitions (xfade)                                            │
│      ├── Color grading pass                                             │
│      └── Audio integration                                              │
│      │                                                                   │
│      ▼                                                                   │
│   7. FINAL OUTPUT (5-30 minutes)                                         │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

## 6.2 Complete Chaining System

```python
import asyncio
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Optional
from loguru import logger

@dataclass
class Scene:
    """Individual scene in the chain"""
    id: int
    prompt: str
    duration: int
    style_hints: dict
    continuation_from: Optional[int] = None
    reference_frame: Optional[str] = None
    generated_url: Optional[str] = None
    local_path: Optional[str] = None
    status: str = "pending"

@dataclass
class StyleGuide:
    """Consistent style across all scenes"""
    aesthetic: str
    color_palette: list[str]
    lighting: str
    camera_style: str
    character_refs: dict
    negative_prompts: list[str]

class LongFormChainer:
    """
    Complete system for generating 30+ clip videos.
    Handles parallel generation, consistency, and stitching.
    """
    
    def __init__(self, 
                 api_key: str,
                 output_dir: str = "./output",
                 max_parallel: int = 5):
        self.api = GrokVideoAPI(api_key)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.max_parallel = max_parallel
        self.scenes: list[Scene] = []
        self.style_guide: Optional[StyleGuide] = None
    
    def set_style_guide(self, guide: StyleGuide):
        """Set consistent style for all generations"""
        self.style_guide = guide
        logger.info(f"Style guide set: {guide.aesthetic}")
    
    def add_scene(self, prompt: str, duration: int = 10, 
                  style_hints: dict = None) -> int:
        """Add a scene to the chain"""
        scene_id = len(self.scenes)
        
        scene = Scene(
            id=scene_id,
            prompt=prompt,
            duration=duration,
            style_hints=style_hints or {},
            continuation_from=scene_id - 1 if scene_id > 0 else None
        )
        
        self.scenes.append(scene)
        logger.info(f"Added scene {scene_id}: {prompt[:50]}...")
        return scene_id
    
    def load_storyboard(self, storyboard_path: str):
        """Load scenes from JSON storyboard file"""
        with open(storyboard_path) as f:
            data = json.load(f)
        
        if "style_guide" in data:
            self.set_style_guide(StyleGuide(**data["style_guide"]))
        
        for scene_data in data["scenes"]:
            self.add_scene(**scene_data)
        
        logger.info(f"Loaded {len(self.scenes)} scenes from {storyboard_path}")
    
    def _build_full_prompt(self, scene: Scene) -> str:
        """Build complete prompt with style guide"""
        parts = []
        
        # Add style context
        if self.style_guide:
            parts.append(f"Style: {self.style_guide.aesthetic}")
            parts.append(f"Lighting: {self.style_guide.lighting}")
            parts.append(f"Camera: {self.style_guide.camera_style}")
        
        # Add continuation hint
        if scene.continuation_from is not None:
            parts.append("Continue seamlessly from previous scene.")
        
        # Main prompt
        parts.append(scene.prompt)
        
        # Scene-specific hints
        if scene.style_hints:
            for key, value in scene.style_hints.items():
                parts.append(f"{key}: {value}")
        
        # Negative prompt
        if self.style_guide and self.style_guide.negative_prompts:
            parts.append(f"Avoid: {', '.join(self.style_guide.negative_prompts)}")
        
        return " | ".join(parts)
    
    async def _generate_scene(self, scene: Scene, 
                              semaphore: asyncio.Semaphore) -> Scene:
        """Generate a single scene (async)"""
        async with semaphore:
            scene.status = "generating"
            logger.info(f"Generating scene {scene.id}...")
            
            try:
                # Build prompt
                full_prompt = self._build_full_prompt(scene)
                
                # Get reference frame if continuing
                reference = None
                if scene.continuation_from is not None:
                    prev_scene = self.scenes[scene.continuation_from]
                    if prev_scene.local_path:
                        reference = self._extract_last_frame_b64(prev_scene.local_path)
                
                # Generate
                result = await asyncio.to_thread(
                    self.api.generate,
                    prompt=full_prompt,
                    duration=scene.duration,
                    reference_image=reference
                )
                
                scene.generated_url = result["video_url"]
                
                # Download
                local_path = self.output_dir / f"scene_{scene.id:03d}.mp4"
                await asyncio.to_thread(
                    self.api.download,
                    scene.generated_url,
                    str(local_path)
                )
                scene.local_path = str(local_path)
                scene.status = "completed"
                
                logger.success(f"Scene {scene.id} completed: {local_path}")
                
            except Exception as e:
                scene.status = f"failed: {e}"
                logger.error(f"Scene {scene.id} failed: {e}")
            
            return scene
    
    async def generate_all_parallel(self) -> list[Scene]:
        """Generate all scenes with controlled parallelism"""
        semaphore = asyncio.Semaphore(self.max_parallel)
        
        # First pass: generate in order to allow continuation references
        # We generate in batches where each batch can be parallel
        batch_size = self.max_parallel
        
        for batch_start in range(0, len(self.scenes), batch_size):
            batch_end = min(batch_start + batch_size, len(self.scenes))
            batch = self.scenes[batch_start:batch_end]
            
            # Wait for previous batch to complete (for continuations)
            if batch_start > 0:
                logger.info(f"Waiting for batch {batch_start//batch_size} to complete...")
            
            tasks = [self._generate_scene(scene, semaphore) for scene in batch]
            await asyncio.gather(*tasks)
            
            logger.info(f"Batch {batch_start//batch_size + 1} complete")
        
        return self.scenes
    
    def stitch_all(self, output_path: str, 
                   transition: str = "fade",
                   transition_duration: float = 0.5) -> str:
        """Stitch all completed scenes into final video"""
        completed = [s for s in self.scenes if s.status == "completed"]
        
        if len(completed) != len(self.scenes):
            failed = [s for s in self.scenes if "failed" in s.status]
            logger.warning(f"{len(failed)} scenes failed, stitching {len(completed)}")
        
        # Sort by ID
        completed.sort(key=lambda s: s.id)
        
        # Build FFmpeg command
        inputs = " ".join([f'-i "{s.local_path}"' for s in completed])
        
        # Build filter complex for transitions
        filter_parts = []
        for i in range(len(completed) - 1):
            clip_duration = completed[i].duration
            offset = clip_duration - transition_duration
            
            if i == 0:
                filter_parts.append(
                    f"[0:v][1:v]xfade=transition={transition}:"
                    f"duration={transition_duration}:offset={offset}[v1]"
                )
            else:
                prev_offset = sum(c.duration for c in completed[:i+1]) - (i+1)*transition_duration
                filter_parts.append(
                    f"[v{i}][{i+1}:v]xfade=transition={transition}:"
                    f"duration={transition_duration}:offset={prev_offset}[v{i+1}]"
                )
        
        filter_complex = ";".join(filter_parts)
        final_label = f"[v{len(completed)-1}]" if filter_parts else "[0:v]"
        
        cmd = f'ffmpeg -y {inputs} -filter_complex "{filter_complex}" -map "{final_label}" "{output_path}"'
        
        logger.info(f"Stitching {len(completed)} clips...")
        os.system(cmd)
        
        logger.success(f"Final video: {output_path}")
        return output_path
    
    def _extract_last_frame_b64(self, video_path: str) -> str:
        """Extract last frame as base64"""
        cap = cv2.VideoCapture(video_path)
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        cap.set(cv2.CAP_PROP_POS_FRAMES, total - 1)
        ret, frame = cap.read()
        cap.release()
        
        _, buffer = cv2.imencode('.jpg', frame)
        return f"data:image/jpeg;base64,{base64.b64encode(buffer).decode()}"


# Example Usage
async def main():
    chainer = LongFormChainer(api_key="your_key", max_parallel=3)
    
    # Set style guide
    chainer.set_style_guide(StyleGuide(
        aesthetic="cinematic sci-fi",
        color_palette=["deep blue", "orange", "teal"],
        lighting="dramatic volumetric",
        camera_style="smooth dolly and tracking shots",
        character_refs={"protagonist": "astronaut_ref.jpg"},
        negative_prompts=["cartoon", "anime", "watermark", "blurry"]
    ))
    
    # Add scenes
    scenes = [
        "Establishing shot: vast space station orbiting Earth",
        "Interior corridor, astronaut floating through",
        "Close-up of astronaut's determined face",
        "Astronaut enters command center, screens glowing",
        "Wide shot of mission control, tension visible",
        "Astronaut initiates sequence, dramatic button press",
        "External shot: station systems powering up",
        "Final wide shot: station against Earth sunrise"
    ]
    
    for scene in scenes:
        chainer.add_scene(scene, duration=10)
    
    # Generate all
    await chainer.generate_all_parallel()
    
    # Stitch
    chainer.stitch_all("final_output.mp4", transition="fade")


if __name__ == "__main__":
    asyncio.run(main())
```



---

# SECTION 7: BLENDING & MORPHING - ADVANCED TECHNIQUES

## 7.1 Understanding Morphing

### Types of Morphing

| Type | Description | Use Case |
|------|-------------|----------|
| **Cross-dissolve** | Simple opacity blend | Quick transitions |
| **Mesh warp** | Triangulation-based | Face/shape morphing |
| **Optical flow** | Motion-guided | Smooth interpolation |
| **Neural morph** | AI-based | Complex transformations |

## 7.2 Delaunay Triangulation Morphing

### Complete Implementation

```python
import cv2
import numpy as np
from scipy.spatial import Delaunay
import dlib

class DelaunayMorpher:
    """
    Professional-grade morphing using Delaunay triangulation.
    Works with facial landmarks or custom point sets.
    """
    
    def __init__(self, use_dlib: bool = True):
        self.use_dlib = use_dlib
        if use_dlib:
            self.detector = dlib.get_frontal_face_detector()
            self.predictor = dlib.shape_predictor(
                "shape_predictor_68_face_landmarks.dat"
            )
    
    def get_landmarks(self, image: np.ndarray) -> np.ndarray:
        """Extract 68 facial landmarks"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.detector(gray)
        
        if len(faces) == 0:
            raise ValueError("No face detected")
        
        shape = self.predictor(gray, faces[0])
        landmarks = np.array([
            [shape.part(i).x, shape.part(i).y] 
            for i in range(68)
        ])
        
        # Add corner and edge points for full image coverage
        h, w = image.shape[:2]
        boundary_pts = np.array([
            [0, 0], [w//2, 0], [w-1, 0],
            [0, h//2], [w-1, h//2],
            [0, h-1], [w//2, h-1], [w-1, h-1]
        ])
        
        return np.vstack([landmarks, boundary_pts])
    
    def get_triangulation(self, points: np.ndarray) -> np.ndarray:
        """Compute Delaunay triangulation"""
        tri = Delaunay(points)
        return tri.simplices
    
    def warp_triangle(self, img: np.ndarray, 
                      src_tri: np.ndarray, 
                      dst_tri: np.ndarray,
                      output: np.ndarray) -> None:
        """Warp a single triangle from src to dst"""
        # Bounding rectangles
        r1 = cv2.boundingRect(src_tri.reshape(1, -1, 2).astype(np.int32))
        r2 = cv2.boundingRect(dst_tri.reshape(1, -1, 2).astype(np.int32))
        
        # Offset triangles to bounding box origin
        tri1_offset = src_tri - np.array([r1[0], r1[1]])
        tri2_offset = dst_tri - np.array([r2[0], r2[1]])
        
        # Crop source region
        src_crop = img[r1[1]:r1[1]+r1[3], r1[0]:r1[0]+r1[2]]
        
        # Affine transform
        M = cv2.getAffineTransform(
            tri1_offset.astype(np.float32),
            tri2_offset.astype(np.float32)
        )
        
        # Warp
        warped = cv2.warpAffine(
            src_crop, M, (r2[2], r2[3]),
            borderMode=cv2.BORDER_REFLECT_101
        )
        
        # Create mask for triangle
        mask = np.zeros((r2[3], r2[2]), dtype=np.float32)
        cv2.fillConvexPoly(mask, tri2_offset.astype(np.int32), 1.0)
        
        # Apply to output
        for c in range(3):
            output[r2[1]:r2[1]+r2[3], r2[0]:r2[0]+r2[2], c] = (
                output[r2[1]:r2[1]+r2[3], r2[0]:r2[0]+r2[2], c] * (1 - mask) +
                warped[:, :, c] * mask
            )
    
    def morph_images(self, img1: np.ndarray, img2: np.ndarray,
                     pts1: np.ndarray, pts2: np.ndarray,
                     alpha: float) -> np.ndarray:
        """
        Morph between two images.
        
        Args:
            img1: Source image
            img2: Target image  
            pts1: Landmarks for img1
            pts2: Landmarks for img2
            alpha: Blend factor (0=img1, 1=img2)
        
        Returns:
            Morphed image
        """
        # Interpolate points
        pts_morph = (1 - alpha) * pts1 + alpha * pts2
        
        # Get triangulation (use averaged points)
        triangles = self.get_triangulation(pts_morph)
        
        # Prepare outputs
        morphed1 = np.zeros_like(img1, dtype=np.float32)
        morphed2 = np.zeros_like(img2, dtype=np.float32)
        
        # Warp each triangle
        for tri_indices in triangles:
            t1 = pts1[tri_indices].astype(np.float32)
            t2 = pts2[tri_indices].astype(np.float32)
            t_morph = pts_morph[tri_indices].astype(np.float32)
            
            self.warp_triangle(img1, t1, t_morph, morphed1)
            self.warp_triangle(img2, t2, t_morph, morphed2)
        
        # Blend
        result = (1 - alpha) * morphed1 + alpha * morphed2
        return result.astype(np.uint8)
    
    def create_morph_sequence(self, img1: np.ndarray, img2: np.ndarray,
                              num_frames: int = 30) -> list[np.ndarray]:
        """Create a sequence of morphed frames"""
        # Get landmarks
        pts1 = self.get_landmarks(img1)
        pts2 = self.get_landmarks(img2)
        
        frames = []
        for i in range(num_frames):
            alpha = i / (num_frames - 1)
            frame = self.morph_images(img1, img2, pts1, pts2, alpha)
            frames.append(frame)
        
        return frames
    
    def save_morph_video(self, img1: np.ndarray, img2: np.ndarray,
                         output_path: str, fps: int = 30,
                         duration: float = 1.0) -> str:
        """Save morph as video file"""
        num_frames = int(fps * duration)
        frames = self.create_morph_sequence(img1, img2, num_frames)
        
        h, w = frames[0].shape[:2]
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (w, h))
        
        for frame in frames:
            out.write(frame)
        
        out.release()
        return output_path


# Usage
morpher = DelaunayMorpher()

# Load images
img1 = cv2.imread("person1.jpg")
img2 = cv2.imread("person2.jpg")

# Create morph video
morpher.save_morph_video(img1, img2, "morph.mp4", fps=30, duration=2.0)
```

## 7.3 Optical Flow Morphing

```python
import cv2
import numpy as np

class OpticalFlowMorpher:
    """
    Morph using dense optical flow for motion-aware blending.
    Better for action shots than triangulation.
    """
    
    def __init__(self):
        self.flow_params = dict(
            pyr_scale=0.5,
            levels=3,
            winsize=15,
            iterations=3,
            poly_n=5,
            poly_sigma=1.2,
            flags=0
        )
    
    def compute_flow(self, frame1: np.ndarray, frame2: np.ndarray) -> np.ndarray:
        """Compute dense optical flow between frames"""
        gray1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY)
        gray2 = cv2.cvtColor(frame2, cv2.COLOR_BGR2GRAY)
        
        flow = cv2.calcOpticalFlowFarneback(
            gray1, gray2, None, **self.flow_params
        )
        
        return flow
    
    def warp_frame(self, frame: np.ndarray, flow: np.ndarray, 
                   scale: float = 1.0) -> np.ndarray:
        """Warp frame according to flow field"""
        h, w = frame.shape[:2]
        
        # Create coordinate grid
        x, y = np.meshgrid(np.arange(w), np.arange(h))
        
        # Apply scaled flow
        map_x = (x + flow[:, :, 0] * scale).astype(np.float32)
        map_y = (y + flow[:, :, 1] * scale).astype(np.float32)
        
        # Remap
        warped = cv2.remap(frame, map_x, map_y, cv2.INTER_LINEAR)
        
        return warped
    
    def morph_frames(self, frame1: np.ndarray, frame2: np.ndarray,
                     alpha: float) -> np.ndarray:
        """
        Morph between frames using optical flow.
        
        Args:
            frame1: Source frame
            frame2: Target frame
            alpha: Blend factor (0=frame1, 1=frame2)
        """
        # Compute bidirectional flow
        flow_forward = self.compute_flow(frame1, frame2)
        flow_backward = self.compute_flow(frame2, frame1)
        
        # Warp both frames toward middle
        warped1 = self.warp_frame(frame1, flow_forward, alpha)
        warped2 = self.warp_frame(frame2, flow_backward, 1 - alpha)
        
        # Blend
        result = cv2.addWeighted(warped1, 1 - alpha, warped2, alpha, 0)
        
        return result
    
    def interpolate_video(self, video_path: str, 
                          multiplier: int = 2) -> str:
        """
        Increase video frame rate using optical flow interpolation.
        
        Args:
            video_path: Input video
            multiplier: Frame rate multiplier (2 = double fps)
        """
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        output_path = video_path.replace('.mp4', f'_x{multiplier}.mp4')
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps * multiplier, (w, h))
        
        ret, prev_frame = cap.read()
        if not ret:
            return None
        
        while True:
            ret, curr_frame = cap.read()
            if not ret:
                break
            
            # Write original frame
            out.write(prev_frame)
            
            # Generate interpolated frames
            for i in range(1, multiplier):
                alpha = i / multiplier
                interp = self.morph_frames(prev_frame, curr_frame, alpha)
                out.write(interp)
            
            prev_frame = curr_frame
        
        # Write final frame
        out.write(prev_frame)
        
        cap.release()
        out.release()
        
        return output_path
```

---

# SECTION 8: FFMPEG MASTERY - COMPLETE REFERENCE

## 8.1 Essential Operations

### Video Information

```bash
# Get detailed info
ffprobe -v quiet -print_format json -show_format -show_streams input.mp4

# Quick info
ffprobe -v error -show_entries format=duration,size,bit_rate -of default=noprint_wrappers=1 input.mp4
```

### Basic Conversions

```bash
# Convert format
ffmpeg -i input.avi -c:v libx264 -c:a aac output.mp4

# Change resolution
ffmpeg -i input.mp4 -vf "scale=1920:1080" output.mp4

# Change aspect ratio with padding
ffmpeg -i input.mp4 -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2" output.mp4

# Extract audio
ffmpeg -i input.mp4 -vn -c:a copy output.aac

# Remove audio
ffmpeg -i input.mp4 -an output_silent.mp4

# Extract frames
ffmpeg -i input.mp4 -vf "fps=1" frame_%04d.png  # 1 frame per second
ffmpeg -i input.mp4 "frame_%04d.png"            # All frames
```

### Speed Manipulation

```bash
# 2x speed (no audio pitch shift)
ffmpeg -i input.mp4 -filter:v "setpts=0.5*PTS" -filter:a "atempo=2.0" output_fast.mp4

# 0.5x speed (slow motion)
ffmpeg -i input.mp4 -filter:v "setpts=2.0*PTS" -filter:a "atempo=0.5" output_slow.mp4

# Variable speed ramp (0.5x -> 2x -> 0.5x)
ffmpeg -i input.mp4 -filter_complex "
  [0:v]setpts='if(lt(N,100),2*PTS,if(lt(N,200),0.5*PTS,2*PTS))'[v];
  [0:a]atempo=0.5,atempo=2,atempo=0.5[a]
" -map "[v]" -map "[a]" output_ramp.mp4
```

## 8.2 Advanced Filters

### Color Grading

```bash
# Teal and orange look
ffmpeg -i input.mp4 -vf "
  curves=b='0/0 0.25/0.15 0.5/0.5 0.75/0.85 1/1':
        g='0/0 0.5/0.5 1/1':
        r='0/0 0.25/0.15 0.5/0.5 0.75/0.85 1/1'
" output_graded.mp4

# Vintage film look
ffmpeg -i input.mp4 -vf "
  curves=vintage,
  noise=alls=20:allf=t,
  vignette=PI/4,
  eq=saturation=0.8:contrast=1.1
" output_vintage.mp4

# Black and white with contrast
ffmpeg -i input.mp4 -vf "
  hue=s=0,
  eq=contrast=1.3:brightness=0.1
" output_bw.mp4

# Color LUT application
ffmpeg -i input.mp4 -vf "lut3d=cinematic.cube" output_lut.mp4
```

### Overlays and Compositing

```bash
# Picture in picture
ffmpeg -i main.mp4 -i pip.mp4 -filter_complex "
  [1:v]scale=320:180[pip];
  [0:v][pip]overlay=W-w-10:H-h-10
" output_pip.mp4

# Watermark
ffmpeg -i input.mp4 -i watermark.png -filter_complex "
  [1:v]colorchannelmixer=aa=0.5[wm];
  [0:v][wm]overlay=10:10
" output_watermarked.mp4

# Multiple overlays
ffmpeg -i bg.mp4 -i overlay1.mp4 -i overlay2.png -filter_complex "
  [1:v]chromakey=0x00FF00:0.1:0.2[ov1];
  [0:v][ov1]overlay=0:0[tmp];
  [tmp][2:v]overlay=W-w-10:H-h-10
" output_multi.mp4

# Blend modes
ffmpeg -i base.mp4 -i effect.mp4 -filter_complex "
  [0:v][1:v]blend=all_mode=addition:all_opacity=0.5
" output_blend.mp4
```

### Text and Graphics

```bash
# Basic text
ffmpeg -i input.mp4 -vf "
  drawtext=text='ECHO PRIME':
           fontfile=/path/to/font.ttf:
           fontsize=72:
           fontcolor=white:
           x=(w-text_w)/2:
           y=50:
           shadowcolor=black:
           shadowx=2:
           shadowy=2
" output_text.mp4

# Animated text (fade in)
ffmpeg -i input.mp4 -vf "
  drawtext=text='Title':
           fontsize=96:
           fontcolor=white@0:
           alpha='if(lt(t,1),t,1)':
           x=(w-text_w)/2:
           y=(h-text_h)/2
" output_fade_text.mp4

# Scrolling credits
ffmpeg -i input.mp4 -vf "
  drawtext=textfile=credits.txt:
           fontsize=48:
           fontcolor=white:
           x=(w-text_w)/2:
           y=h-100*t
" output_credits.mp4

# Progress bar
ffmpeg -i input.mp4 -vf "
  drawbox=x=0:y=ih-10:w=iw*t/10:h=10:color=orange@0.8:t=fill
" output_progress.mp4
```

## 8.3 Transitions

### All xfade Transitions

```bash
# Complete list of transitions
TRANSITIONS=(
  fade wipeleft wiperight wipeup wipedown 
  slideleft slideright slideup slidedown
  circlecrop rectcrop distance fadeblack fadewhite
  radial smoothleft smoothright smoothup smoothdown
  circleopen circleclose vertopen vertclose horzopen horzclose
  dissolve pixelize diagtl diagtr diagbl diagbr
  hlslice hrslice vuslice vdslice hblur fadegrays
  squeezev squeezeh zoomin hlwind hrwind vuwind vdwind
  coverleft coverright coverup coverdown
  revealleft revealright revealup revealdown
)

# Example with each
ffmpeg -i clip1.mp4 -i clip2.mp4 -filter_complex \
  "[0:v][1:v]xfade=transition=radial:duration=1:offset=4" output.mp4
```

### Custom Transition Script

```python
import subprocess
from pathlib import Path

def create_transition_video(clip1: str, clip2: str, 
                           transition: str = "fade",
                           duration: float = 1.0,
                           output: str = "output.mp4") -> str:
    """
    Create video with transition between two clips.
    """
    # Get duration of first clip
    probe = subprocess.run([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        clip1
    ], capture_output=True, text=True)
    
    clip1_duration = float(probe.stdout.strip())
    offset = clip1_duration - duration
    
    cmd = [
        "ffmpeg", "-y",
        "-i", clip1,
        "-i", clip2,
        "-filter_complex",
        f"[0:v][1:v]xfade=transition={transition}:duration={duration}:offset={offset}",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        output
    ]
    
    subprocess.run(cmd, check=True)
    return output


def chain_with_transitions(clips: list[str], 
                          transitions: list[str],
                          duration: float = 0.5,
                          output: str = "final.mp4") -> str:
    """
    Chain multiple clips with different transitions.
    
    Args:
        clips: List of video paths
        transitions: List of transition names (len = len(clips) - 1)
        duration: Transition duration in seconds
        output: Output path
    """
    if len(transitions) != len(clips) - 1:
        raise ValueError("transitions must be len(clips) - 1")
    
    # Get all durations
    durations = []
    for clip in clips:
        probe = subprocess.run([
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            clip
        ], capture_output=True, text=True)
        durations.append(float(probe.stdout.strip()))
    
    # Build filter complex
    inputs = " ".join([f'-i "{c}"' for c in clips])
    
    filter_parts = []
    cumulative_offset = 0
    
    for i in range(len(clips) - 1):
        offset = cumulative_offset + durations[i] - duration
        
        if i == 0:
            filter_parts.append(
                f"[0:v][1:v]xfade=transition={transitions[i]}:"
                f"duration={duration}:offset={offset}[v1]"
            )
        else:
            filter_parts.append(
                f"[v{i}][{i+1}:v]xfade=transition={transitions[i]}:"
                f"duration={duration}:offset={offset}[v{i+1}]"
            )
        
        cumulative_offset = offset
    
    filter_complex = ";".join(filter_parts)
    final_label = f"[v{len(clips)-1}]"
    
    cmd = f'ffmpeg -y {inputs} -filter_complex "{filter_complex}" -map "{final_label}" -c:v libx264 "{output}"'
    
    subprocess.run(cmd, shell=True, check=True)
    return output


# Usage
clips = ["intro.mp4", "main.mp4", "outro.mp4"]
transitions = ["dissolve", "fade"]
chain_with_transitions(clips, transitions, duration=1.0, output="final.mp4")
```

## 8.4 Audio Processing

```bash
# Mix two audio tracks
ffmpeg -i video.mp4 -i music.mp3 -filter_complex "
  [0:a][1:a]amix=inputs=2:duration=first:dropout_transition=2
" -c:v copy output.mp4

# Ducking (lower music when speech present)
ffmpeg -i video.mp4 -i music.mp3 -i voiceover.mp3 -filter_complex "
  [1:a]asplit=2[m1][m2];
  [m1][2:a]sidechaincompress=threshold=0.02:ratio=9:attack=200:release=1000[ducked];
  [ducked][m2]amix=inputs=2
" -map 0:v -map "[ducked]" output.mp4

# Fade audio in/out
ffmpeg -i input.mp4 -af "afade=t=in:st=0:d=2,afade=t=out:st=28:d=2" output.mp4

# Normalize audio
ffmpeg -i input.mp4 -af "loudnorm=I=-16:TP=-1.5:LRA=11" output.mp4

# Add reverb
ffmpeg -i input.mp4 -af "aecho=0.8:0.88:60:0.4" output_reverb.mp4
```



---

# SECTION 9: AUDIO INTEGRATION - ELEVENLABS v3 & BEYOND

## 9.1 ElevenLabs v3 Complete Integration

### Voice Generation with Full Control

```python
from elevenlabs import VoiceSettings, Voice, generate, save, play
from elevenlabs.client import ElevenLabs
import asyncio
from pathlib import Path

class EchoVoiceSystem:
    """
    Complete voice synthesis system for ECHO PRIME.
    Supports all 12 personalities with emotional control.
    """
    
    # ECHO PRIME Voice Matrix
    VOICES = {
        "echo_prime": {
            "voice_id": "echo_prime_cloned_id",
            "description": "Deep, authoritative, calm",
            "default_settings": VoiceSettings(
                stability=0.75,
                similarity_boost=0.85,
                style=0.5,
                use_speaker_boost=True
            )
        },
        "bree": {
            "voice_id": "bree_cloned_id", 
            "description": "Warm, friendly, supportive",
            "default_settings": VoiceSettings(
                stability=0.65,
                similarity_boost=0.80,
                style=0.6,
                use_speaker_boost=True
            )
        },
        "gs343": {
            "voice_id": "gs343_synthetic_id",
            "description": "Mechanical, precise, robotic undertone",
            "default_settings": VoiceSettings(
                stability=0.90,
                similarity_boost=0.70,
                style=0.2,
                use_speaker_boost=False
            )
        },
        "prometheus": {
            "voice_id": "prometheus_id",
            "description": "Wise, ancient, commanding",
            "default_settings": VoiceSettings(
                stability=0.80,
                similarity_boost=0.85,
                style=0.4,
                use_speaker_boost=True
            )
        },
        "commander": {
            "voice_id": "commander_cloned_id",
            "description": "Bobby's voice - Texas authority",
            "default_settings": VoiceSettings(
                stability=0.70,
                similarity_boost=0.95,
                style=0.3,
                use_speaker_boost=True
            )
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
    
    def __init__(self, api_key: str):
        self.client = ElevenLabs(api_key=api_key)
        self.output_dir = Path("./audio_output")
        self.output_dir.mkdir(exist_ok=True)
    
    def apply_emotion(self, base_settings: VoiceSettings, 
                      emotion: str) -> VoiceSettings:
        """Apply emotional modifier to voice settings"""
        if emotion not in self.EMOTIONS:
            return base_settings
        
        mod = self.EMOTIONS[emotion]
        
        return VoiceSettings(
            stability=max(0, min(1, base_settings.stability + mod["stability"])),
            similarity_boost=base_settings.similarity_boost,
            style=max(0, min(1, base_settings.style + mod["style"])),
            use_speaker_boost=base_settings.use_speaker_boost
        )
    
    def generate_speech(self, text: str, voice_name: str = "echo_prime",
                        emotion: str = "neutral",
                        model: str = "eleven_turbo_v2_5") -> bytes:
        """Generate speech with voice and emotion"""
        if voice_name not in self.VOICES:
            raise ValueError(f"Unknown voice: {voice_name}")
        
        voice_config = self.VOICES[voice_name]
        settings = self.apply_emotion(voice_config["default_settings"], emotion)
        
        audio = self.client.generate(
            text=text,
            voice=Voice(
                voice_id=voice_config["voice_id"],
                settings=settings
            ),
            model=model
        )
        
        return audio
    
    def generate_with_ssml(self, ssml_text: str, voice_name: str = "echo_prime") -> bytes:
        """
        Generate speech with SSML markup for fine control.
        
        SSML supports:
        - <break time="500ms"/> - Pauses
        - <emphasis level="strong"> - Emphasis
        - <prosody rate="slow" pitch="+10%"> - Speed/pitch
        - <say-as interpret-as="characters"> - Spelling
        """
        voice_config = self.VOICES[voice_name]
        
        audio = self.client.generate(
            text=ssml_text,
            voice=Voice(voice_id=voice_config["voice_id"]),
            model="eleven_turbo_v2_5"
        )
        
        return audio
    
    def save_audio(self, audio: bytes, filename: str) -> str:
        """Save audio to file"""
        path = self.output_dir / filename
        save(audio, str(path))
        return str(path)
    
    async def generate_dialog(self, script: list[dict]) -> list[str]:
        """
        Generate multi-character dialog asynchronously.
        
        script = [
            {"voice": "echo_prime", "text": "Systems online.", "emotion": "neutral"},
            {"voice": "commander", "text": "Begin the sequence.", "emotion": "serious"},
            {"voice": "bree", "text": "All parameters nominal!", "emotion": "excited"}
        ]
        """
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
        
        # Create filter for gaps
        inputs = " ".join([f'-i "{f}"' for f in audio_files])
        
        filter_parts = []
        for i, f in enumerate(audio_files):
            # Add silence after each clip except last
            if i < len(audio_files) - 1:
                filter_parts.append(f"[{i}:a]apad=pad_dur={gap_ms}ms[a{i}]")
            else:
                filter_parts.append(f"[{i}:a]acopy[a{i}]")
        
        # Concatenate
        concat_inputs = "".join([f"[a{i}]" for i in range(len(audio_files))])
        filter_parts.append(f"{concat_inputs}concat=n={len(audio_files)}:v=0:a=1[out]")
        
        filter_complex = ";".join(filter_parts)
        output_path = str(self.output_dir / output)
        
        cmd = f'ffmpeg -y {inputs} -filter_complex "{filter_complex}" -map "[out]" "{output_path}"'
        subprocess.run(cmd, shell=True, check=True)
        
        return output_path


# Usage Example
async def main():
    voice_system = EchoVoiceSystem(api_key="your_key")
    
    # Single generation
    audio = voice_system.generate_speech(
        "Initiating ECHO OMEGA PRIME systems. All modules responding.",
        voice_name="echo_prime",
        emotion="serious"
    )
    voice_system.save_audio(audio, "echo_startup.mp3")
    
    # SSML generation
    ssml = """
    <speak>
        <prosody rate="slow" pitch="-5%">
            Commander.
        </prosody>
        <break time="300ms"/>
        <emphasis level="strong">All systems are nominal.</emphasis>
        <break time="200ms"/>
        <prosody rate="fast">
            Ready for your orders.
        </prosody>
    </speak>
    """
    ssml_audio = voice_system.generate_with_ssml(ssml, "echo_prime")
    voice_system.save_audio(ssml_audio, "echo_ssml.mp3")
    
    # Multi-character dialog
    script = [
        {"voice": "commander", "text": "What's the system status?", "emotion": "neutral"},
        {"voice": "echo_prime", "text": "All 128 agents are online and awaiting orders.", "emotion": "neutral"},
        {"voice": "bree", "text": "I've prepared the morning briefing, Commander!", "emotion": "warm"},
        {"voice": "gs343", "text": "Zero errors detected. System integrity at 100 percent.", "emotion": "neutral"},
        {"voice": "commander", "text": "Excellent. Let's begin.", "emotion": "serious"}
    ]
    
    audio_files = await voice_system.generate_dialog(script)
    final_dialog = voice_system.concatenate_dialog(audio_files, "morning_briefing.mp3")
    print(f"Dialog saved: {final_dialog}")


if __name__ == "__main__":
    asyncio.run(main())
```

## 9.2 Lip Sync Integration

```python
import cv2
import numpy as np
from pathlib import Path

class LipSyncOverlay:
    """
    Overlay lip-synced audio on generated video.
    Uses phoneme timing for basic sync.
    """
    
    # Phoneme to mouth shape mapping
    VISEMES = {
        "silence": "closed",
        "AA": "open_wide",
        "AE": "open_wide", 
        "AH": "open",
        "AO": "open_round",
        "AW": "open_round",
        "AY": "open",
        "B": "closed",
        "CH": "narrow",
        "D": "narrow",
        "DH": "narrow",
        "EH": "open",
        "ER": "narrow",
        "EY": "narrow",
        "F": "teeth_lip",
        "G": "open",
        "HH": "open",
        "IH": "narrow",
        "IY": "narrow",
        "JH": "narrow",
        "K": "open",
        "L": "narrow",
        "M": "closed",
        "N": "narrow",
        "NG": "open",
        "OW": "round",
        "OY": "round",
        "P": "closed",
        "R": "narrow",
        "S": "narrow",
        "SH": "narrow",
        "T": "narrow",
        "TH": "teeth_lip",
        "UH": "round",
        "UW": "round",
        "V": "teeth_lip",
        "W": "round",
        "Y": "narrow",
        "Z": "narrow",
        "ZH": "narrow"
    }
    
    def get_phoneme_timing(self, audio_path: str) -> list[dict]:
        """
        Extract phoneme timing from audio.
        Uses forced alignment (requires gentle/Montreal-Forced-Aligner).
        """
        # This would use an external aligner
        # For now, return mock data
        return [
            {"start": 0.0, "end": 0.1, "phoneme": "HH"},
            {"start": 0.1, "end": 0.2, "phoneme": "EH"},
            {"start": 0.2, "end": 0.4, "phoneme": "L"},
            {"start": 0.4, "end": 0.5, "phoneme": "OW"},
            # etc.
        ]
    
    def overlay_audio(self, video_path: str, audio_path: str,
                      output_path: str) -> str:
        """Simply overlay audio on video"""
        import subprocess
        
        cmd = [
            "ffmpeg", "-y",
            "-i", video_path,
            "-i", audio_path,
            "-c:v", "copy",
            "-c:a", "aac",
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-shortest",
            output_path
        ]
        
        subprocess.run(cmd, check=True)
        return output_path


# Usage
lip_sync = LipSyncOverlay()
lip_sync.overlay_audio(
    "generated_video.mp4",
    "echo_narration.mp3", 
    "final_with_audio.mp4"
)
```

---

# SECTION 10: GPU ACCELERATION - PRODUCTION PERFORMANCE

## 10.1 TensorRT Face Detection

```python
import tensorrt as trt
import pycuda.driver as cuda
import pycuda.autoinit
import numpy as np
import cv2
from loguru import logger

class TensorRTFaceDetector:
    """
    High-performance face detection using TensorRT.
    5-20x faster than CPU implementations.
    
    Supports:
    - SCRFD (recommended)
    - RetinaFace
    - YuNet
    """
    
    def __init__(self, engine_path: str, input_size: tuple = (640, 640)):
        self.input_size = input_size
        
        # Initialize TensorRT
        self.logger = trt.Logger(trt.Logger.WARNING)
        
        with open(engine_path, 'rb') as f:
            self.engine = trt.Runtime(self.logger).deserialize_cuda_engine(f.read())
        
        self.context = self.engine.create_execution_context()
        
        # Allocate buffers
        self._allocate_buffers()
        
        logger.info(f"TensorRT engine loaded: {engine_path}")
    
    def _allocate_buffers(self):
        """Allocate GPU memory buffers"""
        self.inputs = []
        self.outputs = []
        self.bindings = []
        self.stream = cuda.Stream()
        
        for i in range(self.engine.num_bindings):
            binding = self.engine[i]
            size = trt.volume(self.engine.get_binding_shape(i))
            dtype = trt.nptype(self.engine.get_binding_dtype(i))
            
            # Allocate host and device memory
            host_mem = cuda.pagelocked_empty(size, dtype)
            device_mem = cuda.mem_alloc(host_mem.nbytes)
            
            self.bindings.append(int(device_mem))
            
            if self.engine.binding_is_input(i):
                self.inputs.append({'host': host_mem, 'device': device_mem, 'shape': self.engine.get_binding_shape(i)})
            else:
                self.outputs.append({'host': host_mem, 'device': device_mem, 'shape': self.engine.get_binding_shape(i)})
    
    def preprocess(self, image: np.ndarray) -> np.ndarray:
        """Preprocess image for inference"""
        # Resize
        resized = cv2.resize(image, self.input_size)
        
        # Normalize
        normalized = (resized.astype(np.float32) - 127.5) / 128.0
        
        # CHW format
        transposed = np.transpose(normalized, (2, 0, 1))
        
        # Add batch dimension
        batched = np.expand_dims(transposed, 0)
        
        return np.ascontiguousarray(batched)
    
    def detect(self, image: np.ndarray, conf_threshold: float = 0.5) -> list[dict]:
        """
        Detect faces in image.
        
        Returns:
            List of detections: {"bbox": [x1,y1,x2,y2], "confidence": float, "landmarks": [[x,y],...]}
        """
        orig_h, orig_w = image.shape[:2]
        
        # Preprocess
        input_data = self.preprocess(image)
        
        # Copy to GPU
        np.copyto(self.inputs[0]['host'], input_data.ravel())
        cuda.memcpy_htod_async(self.inputs[0]['device'], self.inputs[0]['host'], self.stream)
        
        # Execute
        self.context.execute_async_v2(self.bindings, self.stream.handle)
        
        # Copy results from GPU
        for out in self.outputs:
            cuda.memcpy_dtoh_async(out['host'], out['device'], self.stream)
        
        self.stream.synchronize()
        
        # Postprocess
        detections = self._postprocess(
            [out['host'].reshape(out['shape']) for out in self.outputs],
            (orig_w, orig_h),
            conf_threshold
        )
        
        return detections
    
    def _postprocess(self, outputs: list, orig_size: tuple, 
                     conf_threshold: float) -> list[dict]:
        """NMS and format detections"""
        # This varies by model - SCRFD example
        # Typically outputs are: scores, bboxes, landmarks
        
        detections = []
        # ... NMS implementation
        
        return detections
    
    def detect_batch(self, images: list[np.ndarray], 
                     conf_threshold: float = 0.5) -> list[list[dict]]:
        """Batch detection for video frames"""
        results = []
        for image in images:
            results.append(self.detect(image, conf_threshold))
        return results


class MediaPipeFaceAnalyzer:
    """
    GPU-accelerated facial landmark detection using MediaPipe.
    478 landmarks including iris tracking.
    """
    
    def __init__(self, max_faces: int = 5, refine_landmarks: bool = True):
        import mediapipe as mp
        
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=max_faces,
            refine_landmarks=refine_landmarks,  # 478 points with iris
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Key landmark indices
        self.LANDMARK_GROUPS = {
            "left_eye": list(range(33, 42)) + list(range(133, 145)),
            "right_eye": list(range(362, 374)) + list(range(382, 387)),
            "nose": list(range(1, 6)) + [168, 6, 197, 195, 5],
            "mouth_outer": list(range(61, 68)) + list(range(78, 96)),
            "mouth_inner": list(range(78, 89)) + list(range(308, 319)),
            "left_eyebrow": list(range(46, 56)),
            "right_eyebrow": list(range(276, 286)),
            "face_oval": list(range(10, 11)) + list(range(338, 339)),
            "left_iris": list(range(468, 473)),  # Only with refine_landmarks
            "right_iris": list(range(473, 478))
        }
    
    def analyze(self, image: np.ndarray) -> list[dict]:
        """
        Analyze faces in image.
        
        Returns:
            List of faces with landmarks and derived metrics
        """
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb)
        
        if not results.multi_face_landmarks:
            return []
        
        faces = []
        h, w = image.shape[:2]
        
        for face_landmarks in results.multi_face_landmarks:
            # Extract all landmarks
            landmarks = np.array([
                [lm.x * w, lm.y * h, lm.z * w]
                for lm in face_landmarks.landmark
            ])
            
            face_data = {
                "landmarks": landmarks,
                "landmark_groups": {},
                "metrics": {}
            }
            
            # Extract grouped landmarks
            for group_name, indices in self.LANDMARK_GROUPS.items():
                face_data["landmark_groups"][group_name] = landmarks[indices]
            
            # Calculate metrics
            face_data["metrics"]["eye_aspect_ratio"] = self._eye_aspect_ratio(landmarks)
            face_data["metrics"]["mouth_aspect_ratio"] = self._mouth_aspect_ratio(landmarks)
            face_data["metrics"]["head_pose"] = self._estimate_head_pose(landmarks)
            
            faces.append(face_data)
        
        return faces
    
    def _eye_aspect_ratio(self, landmarks: np.ndarray) -> float:
        """Calculate eye aspect ratio (blink detection)"""
        # Left eye
        left_eye = landmarks[[33, 160, 158, 133, 153, 144]]
        # Right eye  
        right_eye = landmarks[[362, 385, 387, 263, 373, 380]]
        
        def ear(eye):
            v1 = np.linalg.norm(eye[1] - eye[5])
            v2 = np.linalg.norm(eye[2] - eye[4])
            h = np.linalg.norm(eye[0] - eye[3])
            return (v1 + v2) / (2.0 * h)
        
        return (ear(left_eye) + ear(right_eye)) / 2.0
    
    def _mouth_aspect_ratio(self, landmarks: np.ndarray) -> float:
        """Calculate mouth aspect ratio (talking detection)"""
        mouth = landmarks[[61, 291, 0, 17]]  # Corners and top/bottom
        
        v = np.linalg.norm(mouth[2] - mouth[3])
        h = np.linalg.norm(mouth[0] - mouth[1])
        
        return v / h if h > 0 else 0
    
    def _estimate_head_pose(self, landmarks: np.ndarray) -> dict:
        """Estimate head rotation (pitch, yaw, roll)"""
        # 3D model points (generic face model)
        model_points = np.array([
            [0.0, 0.0, 0.0],          # Nose tip
            [0.0, -330.0, -65.0],     # Chin
            [-225.0, 170.0, -135.0],  # Left eye corner
            [225.0, 170.0, -135.0],   # Right eye corner
            [-150.0, -150.0, -125.0], # Left mouth corner
            [150.0, -150.0, -125.0]   # Right mouth corner
        ], dtype=np.float64)
        
        # 2D image points
        image_points = landmarks[[1, 152, 33, 263, 61, 291], :2]
        
        # Camera matrix (approximate)
        focal_length = 1000
        center = (320, 240)
        camera_matrix = np.array([
            [focal_length, 0, center[0]],
            [0, focal_length, center[1]],
            [0, 0, 1]
        ], dtype=np.float64)
        
        dist_coeffs = np.zeros((4, 1))
        
        # Solve PnP
        success, rotation_vector, translation_vector = cv2.solvePnP(
            model_points, image_points, camera_matrix, dist_coeffs
        )
        
        if not success:
            return {"pitch": 0, "yaw": 0, "roll": 0}
        
        # Convert to Euler angles
        rotation_matrix, _ = cv2.Rodrigues(rotation_vector)
        
        # Extract angles
        pitch = np.arctan2(rotation_matrix[2, 1], rotation_matrix[2, 2])
        yaw = np.arctan2(-rotation_matrix[2, 0], 
                         np.sqrt(rotation_matrix[2, 1]**2 + rotation_matrix[2, 2]**2))
        roll = np.arctan2(rotation_matrix[1, 0], rotation_matrix[0, 0])
        
        return {
            "pitch": np.degrees(pitch),
            "yaw": np.degrees(yaw),
            "roll": np.degrees(roll)
        }


# Usage
detector = TensorRTFaceDetector("scrfd_10g.engine")
analyzer = MediaPipeFaceAnalyzer()

# Process video frame
frame = cv2.imread("frame.jpg")

# Detect faces
faces_detected = detector.detect(frame)

# Analyze landmarks
faces_analyzed = analyzer.analyze(frame)
```



---

# SECTION 11: PRODUCTION PIPELINES - ECHO PRIME INTEGRATION

## 11.1 Swarm-Scale Video Generation Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    ECHO PRIME VIDEO GENERATION SWARM                         │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────────┐                                                         │
│  │  COMMANDER UI   │◀──────── Job Submission ────────────────────┐          │
│  │  (Claude.ai)    │                                              │          │
│  └────────┬────────┘                                              │          │
│           │                                                       │          │
│           ▼                                                       │          │
│  ┌─────────────────┐      ┌─────────────────┐      ┌─────────────┴───┐      │
│  │  ORCHESTRATOR   │──────│  JOB QUEUE      │──────│  STATUS MONITOR │      │
│  │  (Echo Prime)   │      │  (Redis/Cloud)  │      │  (WebSocket)    │      │
│  └────────┬────────┘      └────────┬────────┘      └─────────────────┘      │
│           │                        │                                         │
│           ▼                        ▼                                         │
│  ┌─────────────────────────────────────────────────────────────────┐        │
│  │                    WORKER SWARM (128 Agents)                     │        │
│  │  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐   │        │
│  │  │Worker 1 │ │Worker 2 │ │Worker 3 │ │ ... 64  │ │ ... 128 │   │        │
│  │  │(Grok)   │ │(Veo)    │ │(Sora)   │ │         │ │         │   │        │
│  │  └────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘   │        │
│  └───────┼──────────┼──────────┼──────────┼──────────┼────────────┘        │
│          │          │          │          │          │                      │
│          ▼          ▼          ▼          ▼          ▼                      │
│  ┌─────────────────────────────────────────────────────────────────┐        │
│  │                    OUTPUT PROCESSING PIPELINE                    │        │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐            │        │
│  │  │Consistency│ │  Morph/  │ │  Audio   │ │  Final   │            │        │
│  │  │  Check   │▶│  Blend   │▶│  Overlay │▶│  Render  │            │        │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────┘            │        │
│  └─────────────────────────────────────────────────────────────────┘        │
│                                    │                                         │
│                                    ▼                                         │
│  ┌─────────────────────────────────────────────────────────────────┐        │
│  │                    STORAGE & DELIVERY                            │        │
│  │  ├── R2 Storage (Raw clips)                                      │        │
│  │  ├── CDN (Final videos)                                          │        │
│  │  └── Crystal Memory (Metadata, prompts, settings)                │        │
│  └─────────────────────────────────────────────────────────────────┘        │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 11.2 Complete Production Pipeline

```python
import asyncio
import redis
import json
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
from typing import Optional, Callable
from loguru import logger
import httpx

class JobStatus(Enum):
    PENDING = "pending"
    GENERATING = "generating"
    POST_PROCESSING = "post_processing"
    COMPLETED = "completed"
    FAILED = "failed"

@dataclass
class VideoJob:
    """Single video generation job"""
    job_id: str
    prompt: str
    duration: int = 10
    style: str = "cinematic"
    api_provider: str = "grok"
    priority: int = 5
    status: JobStatus = JobStatus.PENDING
    video_url: Optional[str] = None
    local_path: Optional[str] = None
    error: Optional[str] = None
    metadata: dict = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

@dataclass
class VideoProject:
    """Multi-clip video project"""
    project_id: str
    name: str
    scenes: list[VideoJob]
    style_guide: dict
    output_settings: dict
    status: str = "pending"
    final_video: Optional[str] = None

class VideoProductionPipeline:
    """
    Complete video production pipeline for ECHO PRIME.
    Handles job queuing, parallel generation, post-processing, and delivery.
    """
    
    def __init__(self, 
                 redis_url: str = "redis://localhost:6379",
                 r2_bucket: str = "echo-videos",
                 max_workers: int = 10):
        
        self.redis = redis.from_url(redis_url)
        self.r2_bucket = r2_bucket
        self.max_workers = max_workers
        
        # API clients
        self.apis = {
            "grok": GrokVideoAPI(api_key=self._get_key("grok")),
            "veo": VeoVideoGenerator(api_key=self._get_key("veo")),
            "runway": RunwayGenerator(api_key=self._get_key("runway")),
            "replicate": ReplicateAPI(api_key=self._get_key("replicate"))
        }
        
        # Processing components
        self.morpher = DelaunayMorpher()
        self.flow_morpher = OpticalFlowMorpher()
        self.voice_system = EchoVoiceSystem(api_key=self._get_key("elevenlabs"))
        
        self.output_dir = Path("./video_output")
        self.output_dir.mkdir(exist_ok=True)
        
        logger.info(f"Pipeline initialized with {max_workers} workers")
    
    def _get_key(self, service: str) -> str:
        """Get API key from vault"""
        # Integration with Prometheus Vault
        return os.environ.get(f"{service.upper()}_API_KEY", "")
    
    # ========================
    # JOB QUEUE MANAGEMENT
    # ========================
    
    def submit_job(self, job: VideoJob) -> str:
        """Submit a single job to the queue"""
        self.redis.zadd(
            "video_jobs:pending",
            {json.dumps(asdict(job)): job.priority}
        )
        self.redis.hset(
            f"video_job:{job.job_id}",
            mapping={"status": job.status.value, "data": json.dumps(asdict(job))}
        )
        
        logger.info(f"Job {job.job_id} submitted (priority: {job.priority})")
        return job.job_id
    
    def submit_project(self, project: VideoProject) -> str:
        """Submit a multi-scene project"""
        # Store project
        self.redis.hset(
            f"video_project:{project.project_id}",
            mapping={
                "status": project.status,
                "data": json.dumps(asdict(project))
            }
        )
        
        # Submit all scene jobs
        for i, scene in enumerate(project.scenes):
            scene.metadata["project_id"] = project.project_id
            scene.metadata["scene_index"] = i
            self.submit_job(scene)
        
        logger.info(f"Project {project.project_id} submitted ({len(project.scenes)} scenes)")
        return project.project_id
    
    def get_next_job(self) -> Optional[VideoJob]:
        """Get highest priority pending job"""
        result = self.redis.zpopmax("video_jobs:pending")
        if not result:
            return None
        
        job_data = json.loads(result[0][0])
        return VideoJob(**job_data)
    
    def update_job_status(self, job_id: str, status: JobStatus, 
                          video_url: str = None, error: str = None):
        """Update job status"""
        updates = {"status": status.value}
        if video_url:
            updates["video_url"] = video_url
        if error:
            updates["error"] = error
        
        self.redis.hset(f"video_job:{job_id}", mapping=updates)
        
        # Publish status update for real-time monitoring
        self.redis.publish(
            "video_jobs:status",
            json.dumps({"job_id": job_id, "status": status.value})
        )
    
    # ========================
    # GENERATION WORKERS
    # ========================
    
    async def worker(self, worker_id: int):
        """Worker coroutine that processes jobs from queue"""
        logger.info(f"Worker {worker_id} started")
        
        while True:
            job = self.get_next_job()
            
            if not job:
                await asyncio.sleep(1)
                continue
            
            logger.info(f"Worker {worker_id} processing job {job.job_id}")
            
            try:
                self.update_job_status(job.job_id, JobStatus.GENERATING)
                
                # Select API based on job config
                api = self.apis.get(job.api_provider, self.apis["grok"])
                
                # Generate video
                result = await asyncio.to_thread(
                    api.generate,
                    prompt=job.prompt,
                    duration=job.duration
                )
                
                # Download to local storage
                local_path = await self._download_video(
                    result["video_url"],
                    f"{job.job_id}.mp4"
                )
                
                # Upload to R2
                r2_url = await self._upload_to_r2(local_path, job.job_id)
                
                self.update_job_status(
                    job.job_id, 
                    JobStatus.COMPLETED,
                    video_url=r2_url
                )
                
                logger.success(f"Job {job.job_id} completed")
                
                # Check if part of project
                if "project_id" in job.metadata:
                    await self._check_project_completion(job.metadata["project_id"])
                
            except Exception as e:
                logger.error(f"Job {job.job_id} failed: {e}")
                self.update_job_status(job.job_id, JobStatus.FAILED, error=str(e))
    
    async def _download_video(self, url: str, filename: str) -> str:
        """Download video from URL"""
        local_path = self.output_dir / filename
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url)
            with open(local_path, 'wb') as f:
                f.write(response.content)
        
        return str(local_path)
    
    async def _upload_to_r2(self, local_path: str, key: str) -> str:
        """Upload to Cloudflare R2"""
        # R2 upload implementation
        import boto3
        
        s3 = boto3.client(
            's3',
            endpoint_url=f'https://{os.environ["CF_ACCOUNT_ID"]}.r2.cloudflarestorage.com',
            aws_access_key_id=os.environ["R2_ACCESS_KEY"],
            aws_secret_access_key=os.environ["R2_SECRET_KEY"]
        )
        
        s3.upload_file(local_path, self.r2_bucket, f"videos/{key}.mp4")
        
        return f"https://videos.echo-op.com/{key}.mp4"
    
    async def _check_project_completion(self, project_id: str):
        """Check if all project scenes are complete, trigger stitching if so"""
        project_data = self.redis.hget(f"video_project:{project_id}", "data")
        project = VideoProject(**json.loads(project_data))
        
        # Check all job statuses
        all_complete = True
        for scene in project.scenes:
            status = self.redis.hget(f"video_job:{scene.job_id}", "status")
            if status != JobStatus.COMPLETED.value:
                all_complete = False
                break
        
        if all_complete:
            logger.info(f"Project {project_id} all scenes complete, starting post-processing")
            await self._process_project(project)
    
    # ========================
    # POST-PROCESSING
    # ========================
    
    async def _process_project(self, project: VideoProject):
        """Full post-processing pipeline for completed project"""
        try:
            # 1. Collect all clip paths
            clip_paths = []
            for scene in project.scenes:
                job_data = self.redis.hget(f"video_job:{scene.job_id}", "data")
                job = VideoJob(**json.loads(job_data))
                clip_paths.append(self.output_dir / f"{job.job_id}.mp4")
            
            # 2. Consistency check and adjustment
            adjusted_clips = await self._adjust_consistency(clip_paths, project.style_guide)
            
            # 3. Add transitions
            transitioned = await self._add_transitions(
                adjusted_clips,
                project.output_settings.get("transition", "fade"),
                project.output_settings.get("transition_duration", 0.5)
            )
            
            # 4. Add audio if specified
            if project.output_settings.get("narration"):
                transitioned = await self._add_narration(
                    transitioned,
                    project.output_settings["narration"]
                )
            
            # 5. Final render
            final_path = self.output_dir / f"{project.project_id}_final.mp4"
            await self._final_render(transitioned, final_path, project.output_settings)
            
            # 6. Upload final
            final_url = await self._upload_to_r2(str(final_path), f"{project.project_id}_final")
            
            # Update project status
            self.redis.hset(
                f"video_project:{project.project_id}",
                mapping={
                    "status": "completed",
                    "final_video": final_url
                }
            )
            
            logger.success(f"Project {project.project_id} completed: {final_url}")
            
        except Exception as e:
            logger.error(f"Project {project.project_id} post-processing failed: {e}")
            self.redis.hset(
                f"video_project:{project.project_id}",
                mapping={"status": "failed", "error": str(e)}
            )
    
    async def _adjust_consistency(self, clip_paths: list, style_guide: dict) -> list:
        """Apply color grading and consistency adjustments"""
        adjusted = []
        
        for i, clip in enumerate(clip_paths):
            output = self.output_dir / f"adjusted_{i:03d}.mp4"
            
            # FFmpeg color grading based on style guide
            filter_parts = []
            
            if style_guide.get("color_grading") == "teal_and_orange":
                filter_parts.append("curves=b='0/0 0.25/0.15 0.5/0.5 0.75/0.85 1/1'")
            
            if style_guide.get("contrast"):
                filter_parts.append(f"eq=contrast={style_guide['contrast']}")
            
            if style_guide.get("saturation"):
                filter_parts.append(f"eq=saturation={style_guide['saturation']}")
            
            filter_str = ",".join(filter_parts) if filter_parts else "copy"
            
            cmd = f'ffmpeg -y -i "{clip}" -vf "{filter_str}" "{output}"'
            await asyncio.to_thread(os.system, cmd)
            
            adjusted.append(output)
        
        return adjusted
    
    async def _add_transitions(self, clips: list, transition: str, duration: float) -> str:
        """Stitch clips with transitions"""
        output = self.output_dir / "transitioned.mp4"
        
        # Build xfade filter
        inputs = " ".join([f'-i "{c}"' for c in clips])
        
        filter_parts = []
        for i in range(len(clips) - 1):
            # Get clip duration
            probe = await asyncio.to_thread(
                subprocess.run,
                ["ffprobe", "-v", "error", "-show_entries", "format=duration",
                 "-of", "default=noprint_wrappers=1:nokey=1", str(clips[i])],
                capture_output=True, text=True
            )
            clip_duration = float(probe.stdout.strip())
            offset = clip_duration - duration + (i * (clip_duration - duration))
            
            if i == 0:
                filter_parts.append(
                    f"[0:v][1:v]xfade=transition={transition}:duration={duration}:offset={offset}[v1]"
                )
            else:
                filter_parts.append(
                    f"[v{i}][{i+1}:v]xfade=transition={transition}:duration={duration}:offset={offset}[v{i+1}]"
                )
        
        filter_complex = ";".join(filter_parts)
        final_label = f"[v{len(clips)-1}]"
        
        cmd = f'ffmpeg -y {inputs} -filter_complex "{filter_complex}" -map "{final_label}" "{output}"'
        await asyncio.to_thread(os.system, cmd)
        
        return str(output)
    
    async def _add_narration(self, video_path: str, narration_config: dict) -> str:
        """Add voice narration using ElevenLabs"""
        output = self.output_dir / "narrated.mp4"
        
        # Generate narration audio
        audio = self.voice_system.generate_speech(
            text=narration_config["text"],
            voice_name=narration_config.get("voice", "echo_prime"),
            emotion=narration_config.get("emotion", "neutral")
        )
        
        audio_path = self.output_dir / "narration.mp3"
        self.voice_system.save_audio(audio, str(audio_path))
        
        # Mix with video
        cmd = f'''ffmpeg -y -i "{video_path}" -i "{audio_path}" -filter_complex "
            [0:a][1:a]amix=inputs=2:duration=first:weights='0.3 1.0'
        " -c:v copy "{output}"'''
        
        await asyncio.to_thread(os.system, cmd)
        
        return str(output)
    
    async def _final_render(self, video_path: str, output_path: str, settings: dict):
        """Final render with quality settings"""
        resolution = settings.get("resolution", "1920x1080")
        codec = settings.get("codec", "h264")
        quality = settings.get("quality", "high")
        
        crf = {"low": 28, "medium": 23, "high": 18, "ultra": 15}.get(quality, 23)
        
        cmd = f'''ffmpeg -y -i "{video_path}" \
            -vf "scale={resolution}" \
            -c:v lib{codec} -crf {crf} \
            -c:a aac -b:a 192k \
            "{output_path}"'''
        
        await asyncio.to_thread(os.system, cmd)
    
    # ========================
    # PIPELINE CONTROL
    # ========================
    
    async def start(self):
        """Start the production pipeline"""
        logger.info(f"Starting pipeline with {self.max_workers} workers...")
        
        workers = [
            asyncio.create_task(self.worker(i))
            for i in range(self.max_workers)
        ]
        
        await asyncio.gather(*workers)
    
    def get_stats(self) -> dict:
        """Get pipeline statistics"""
        return {
            "pending_jobs": self.redis.zcard("video_jobs:pending"),
            "active_workers": self.max_workers,
            "completed_today": self.redis.get("stats:completed_today") or 0,
            "failed_today": self.redis.get("stats:failed_today") or 0
        }


# ========================
# USAGE EXAMPLE
# ========================

async def create_echo_prime_intro():
    """Create ECHO PRIME awakening video"""
    
    pipeline = VideoProductionPipeline(
        redis_url="redis://localhost:6379",
        max_workers=5
    )
    
    # Create project
    project = VideoProject(
        project_id="echo_awakening_001",
        name="ECHO PRIME Awakening Sequence",
        style_guide={
            "aesthetic": "cinematic sci-fi",
            "color_grading": "teal_and_orange",
            "contrast": 1.2,
            "saturation": 0.9
        },
        output_settings={
            "resolution": "1920x1080",
            "codec": "h265",
            "quality": "ultra",
            "transition": "fade",
            "transition_duration": 1.0,
            "narration": {
                "text": "Initializing ECHO OMEGA PRIME. All systems coming online. Authority level eleven point zero confirmed. Commander, I am awake.",
                "voice": "echo_prime",
                "emotion": "serious"
            }
        },
        scenes=[
            VideoJob(
                job_id="scene_001",
                prompt="Vast crystalline neural core suspended in deep space void, thousands of hexagonal crystals in deep purple flickering to life, orange energy cascading through lattice, cinematic, volumetric lighting",
                duration=8,
                api_provider="grok"
            ),
            VideoJob(
                job_id="scene_002", 
                prompt="Continue seamlessly: cobalt blue lightning arcing between crystal nodes, energy building exponentially from purple to orange to brilliant white, epic scale",
                duration=6,
                api_provider="grok"
            ),
            VideoJob(
                job_id="scene_003",
                prompt="Continue seamlessly: singular eye-like aperture opens at center of crystal core, organic light iris with swirling galaxy of orange and cobalt, digital code streams outward",
                duration=8,
                api_provider="grok"
            ),
            VideoJob(
                job_id="scene_004",
                prompt="Text ECHO PRIME materializes in space, shatters into particles, reforms as AUTHORITY 11.0 SOVEREIGN, crystals fully illuminate revealing vast interconnected consciousness",
                duration=8,
                api_provider="grok"
            )
        ]
    )
    
    # Submit and start
    pipeline.submit_project(project)
    
    # In production, this would run continuously
    # For demo, we'll process just this project
    await pipeline.start()


if __name__ == "__main__":
    asyncio.run(create_echo_prime_intro())
```

---

# SECTION 12: TROUBLESHOOTING & BEST PRACTICES

## 12.1 Common Issues and Solutions

### Generation Quality Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Flickering/inconsistent frames | Low CFG, unstable prompt | Increase CFG to 12-15, add consistency keywords |
| Character drift | No reference anchoring | Use reference images, LoRA, or seed locking |
| Blurry output | Resolution mismatch, low steps | Match input/output resolution, increase steps |
| Unnatural motion | Physics violations | Use transformer models (Sora, Veo) for better physics |
| Style inconsistency | Vague style prompts | Be specific: "in the style of [specific director/film]" |

### Chaining Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Visible seams | Insufficient overlap | Use 1-2s overlap, optical flow morphing |
| Color shifts | Inconsistent prompts | Add "match previous" keywords, apply LUT |
| Motion discontinuity | Abrupt action changes | End clips with transitional motion |
| Audio sync issues | Variable frame rates | Normalize all clips to same FPS before stitching |

### Performance Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Slow generation | CPU-bound operations | Enable GPU acceleration, use TensorRT |
| Memory errors | Large batch sizes | Reduce parallel workers, process sequentially |
| Queue buildup | Too many jobs | Scale workers, use cloud functions |
| Failed uploads | Network timeouts | Implement retry logic, chunked uploads |

## 12.2 Best Practices Checklist

```markdown
## Pre-Production
- [ ] Define clear style guide (colors, lighting, camera style)
- [ ] Create character reference sheets if needed
- [ ] Write all prompts with consistency keywords
- [ ] Test single scene before full project
- [ ] Estimate costs and generation time

## Production
- [ ] Use seed locking for reproducibility
- [ ] Generate clips with 1-2s overlap for blending
- [ ] Monitor generation in real-time
- [ ] Quality check each clip before chaining
- [ ] Keep backups of all raw clips

## Post-Production
- [ ] Apply consistent color grading
- [ ] Use appropriate transitions (not over-styled)
- [ ] Mix audio levels properly (narration vs ambient)
- [ ] Final review at 100% scale
- [ ] Export in appropriate format for delivery

## Optimization
- [ ] Use GPU acceleration for processing
- [ ] Batch similar operations
- [ ] Cache intermediate results
- [ ] Use CDN for delivery
- [ ] Monitor and log all operations
```

---

# APPENDIX A: QUICK REFERENCE CARDS

## Prompt Formula
```
[WHO/WHAT] + [DOING WHAT] + [WHERE] + [STYLE] + [CAMERA] + [LIGHTING] + [CONSISTENCY]
```

## FFmpeg Essentials
```bash
# Concatenate: ffmpeg -f concat -safe 0 -i list.txt -c copy out.mp4
# Transition:  ffmpeg -i a.mp4 -i b.mp4 -filter_complex "[0][1]xfade=fade:d=1:o=9" out.mp4
# Add audio:   ffmpeg -i video.mp4 -i audio.mp3 -c:v copy -c:a aac out.mp4
# Scale:       ffmpeg -i in.mp4 -vf "scale=1920:1080" out.mp4
# Speed:       ffmpeg -i in.mp4 -filter:v "setpts=0.5*PTS" out.mp4
```

## API Quick Reference
```python
# Grok
grok.generate(prompt="...", duration=10, style="cinematic")
grok.extend(video_url="...", prompt="continue...", duration=7)

# Veo
veo.generate_multi_scene({"scenes": [...]})

# ElevenLabs
voice.generate_speech(text="...", voice_name="echo_prime", emotion="serious")
```

---

**Document Version:** 4.0 EXPANDED
**Last Updated:** 2026-01-19
**Tags:** #ai-video #grok #veo #sora #ffmpeg #elevenlabs #chaining #morphing #echo-prime #production-pipeline
**Location:** I:\DOCUMENTATION_SYSTEM\AI_VIDEO_GENERATION\
