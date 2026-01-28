"""
Video Production Pipeline - Complete Orchestration
Full documentation: I:\DOCUMENTATION_SYSTEM\AI_VIDEO_GENERATION\
"""

import asyncio
import json
import os
import subprocess
from dataclasses import asdict
from pathlib import Path
from typing import Optional, Callable
from loguru import logger

from .jobs import VideoJob, VideoProject, JobStatus
from .generators import GrokVideoAPI, VeoVideoGenerator, ReplicateAPI
from .processing import DelaunayMorpher, OpticalFlowMorpher
from .audio import EchoVoiceSystem


class VideoProductionPipeline:
    """
    Complete video production pipeline for ECHO PRIME.
    Handles job queuing, parallel generation, post-processing, and delivery.
    """
    
    def __init__(self,
                 redis_url: str = None,
                 output_dir: str = "./video_output",
                 max_workers: int = 5):
        
        self.redis_url = redis_url or os.getenv("REDIS_URL", "redis://localhost:6379")
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.max_workers = max_workers
        
        # Try to initialize Redis
        self._redis = None
        
        # API clients (lazy loaded)
        self._apis = {}
        
        # Processing components
        self.morpher = DelaunayMorpher()
        self.flow_morpher = OpticalFlowMorpher()
        self._voice_system = None
        
        # Job tracking (in-memory fallback)
        self._jobs: dict[str, VideoJob] = {}
        self._projects: dict[str, VideoProject] = {}
        self._pending_queue: list[VideoJob] = []
        
        logger.info(f"Pipeline initialized: {self.output_dir}")
    
    @property
    def redis(self):
        """Lazy load Redis connection"""
        if self._redis is None:
            try:
                import redis
                self._redis = redis.from_url(self.redis_url)
                self._redis.ping()
                logger.info("Redis connected")
            except Exception as e:
                logger.warning(f"Redis unavailable, using in-memory: {e}")
                self._redis = None
        return self._redis
    
    @property
    def voice_system(self):
        """Lazy load voice system"""
        if self._voice_system is None:
            self._voice_system = EchoVoiceSystem()
        return self._voice_system
    
    def get_api(self, provider: str):
        """Get or create API client for provider"""
        if provider not in self._apis:
            if provider == "grok":
                self._apis[provider] = GrokVideoAPI(os.getenv("GROK_API_KEY", ""))
            elif provider == "veo":
                self._apis[provider] = VeoVideoGenerator(os.getenv("VEO_API_KEY", ""))
            elif provider == "replicate":
                self._apis[provider] = ReplicateAPI(os.getenv("REPLICATE_API_KEY", ""))
            else:
                raise ValueError(f"Unknown provider: {provider}")
        return self._apis[provider]
    
    # ========================
    # JOB QUEUE MANAGEMENT
    # ========================
    
    def submit_job(self, job: VideoJob) -> str:
        """Submit a single job to the queue"""
        if self.redis:
            self.redis.zadd(
                "video_jobs:pending",
                {json.dumps(asdict(job)): job.priority}
            )
            self.redis.hset(
                f"video_job:{job.job_id}",
                mapping={"status": job.status.value, "data": json.dumps(asdict(job))}
            )
        else:
            # In-memory fallback
            self._jobs[job.job_id] = job
            self._pending_queue.append(job)
            self._pending_queue.sort(key=lambda j: -j.priority)
        
        logger.info(f"Job {job.job_id} submitted (priority: {job.priority})")
        return job.job_id
    
    def submit_project(self, project: VideoProject) -> str:
        """Submit a multi-scene project"""
        if self.redis:
            self.redis.hset(
                f"video_project:{project.project_id}",
                mapping={"status": project.status, "data": json.dumps(asdict(project))}
            )
        else:
            self._projects[project.project_id] = project
        
        # Submit all scene jobs
        for i, scene in enumerate(project.scenes):
            scene.metadata["project_id"] = project.project_id
            scene.metadata["scene_index"] = i
            self.submit_job(scene)
        
        logger.info(f"Project {project.project_id} submitted ({len(project.scenes)} scenes)")
        return project.project_id
    
    def get_next_job(self) -> Optional[VideoJob]:
        """Get highest priority pending job"""
        if self.redis:
            result = self.redis.zpopmax("video_jobs:pending")
            if not result:
                return None
            job_data = json.loads(result[0][0])
            job_data["status"] = JobStatus(job_data["status"])
            return VideoJob(**job_data)
        else:
            if self._pending_queue:
                return self._pending_queue.pop(0)
            return None
    
    def update_job_status(self, job_id: str, status: JobStatus,
                          video_url: str = None, error: str = None):
        """Update job status"""
        if self.redis:
            updates = {"status": status.value}
            if video_url:
                updates["video_url"] = video_url
            if error:
                updates["error"] = error
            self.redis.hset(f"video_job:{job_id}", mapping=updates)
            self.redis.publish(
                "video_jobs:status",
                json.dumps({"job_id": job_id, "status": status.value})
            )
        else:
            if job_id in self._jobs:
                self._jobs[job_id].status = status
                if video_url:
                    self._jobs[job_id].video_url = video_url
                if error:
                    self._jobs[job_id].error = error
    
    def get_job_status(self, job_id: str) -> Optional[dict]:
        """Get job status"""
        if self.redis:
            data = self.redis.hgetall(f"video_job:{job_id}")
            if data:
                return {k.decode(): v.decode() for k, v in data.items()}
            return None
        else:
            if job_id in self._jobs:
                job = self._jobs[job_id]
                return {
                    "status": job.status.value,
                    "video_url": job.video_url,
                    "error": job.error
                }
            return None

    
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
                api = self.get_api(job.api_provider)
                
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
                
                self.update_job_status(
                    job.job_id,
                    JobStatus.COMPLETED,
                    video_url=local_path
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
        import httpx
        
        local_path = self.output_dir / filename
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url)
            with open(local_path, 'wb') as f:
                f.write(response.content)
        
        return str(local_path)
    
    async def _check_project_completion(self, project_id: str):
        """Check if all project scenes are complete, trigger stitching if so"""
        if self.redis:
            project_data = self.redis.hget(f"video_project:{project_id}", "data")
            if project_data:
                project_dict = json.loads(project_data)
                # Reconstruct scenes
                scenes = [VideoJob(**s) for s in project_dict["scenes"]]
                project = VideoProject(
                    project_id=project_dict["project_id"],
                    name=project_dict["name"],
                    scenes=scenes,
                    style_guide=project_dict.get("style_guide", {}),
                    output_settings=project_dict.get("output_settings", {})
                )
            else:
                return
        else:
            project = self._projects.get(project_id)
            if not project:
                return
        
        # Check all job statuses
        all_complete = True
        for scene in project.scenes:
            status = self.get_job_status(scene.job_id)
            if not status or status.get("status") != JobStatus.COMPLETED.value:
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
                status = self.get_job_status(scene.job_id)
                if status and status.get("video_url"):
                    clip_paths.append(Path(status["video_url"]))
            
            if not clip_paths:
                raise ValueError("No clips found for project")
            
            # 2. Consistency check and adjustment
            adjusted_clips = await self._adjust_consistency(clip_paths, project.style_guide)
            
            # 3. Add transitions
            transition = project.output_settings.get("transition", "fade")
            duration = project.output_settings.get("transition_duration", 0.5)
            transitioned = await self._add_transitions(adjusted_clips, transition, duration)
            
            # 4. Add audio if specified
            if project.output_settings.get("narration"):
                transitioned = await self._add_narration(
                    transitioned,
                    project.output_settings["narration"]
                )
            
            # 5. Final render
            final_path = self.output_dir / f"{project.project_id}_final.mp4"
            await self._final_render(transitioned, str(final_path), project.output_settings)
            
            # Update project status
            if self.redis:
                self.redis.hset(
                    f"video_project:{project.project_id}",
                    mapping={"status": "completed", "final_video": str(final_path)}
                )
            else:
                project.status = "completed"
                project.final_video = str(final_path)
            
            logger.success(f"Project {project.project_id} completed: {final_path}")
            
        except Exception as e:
            logger.error(f"Project {project.project_id} post-processing failed: {e}")
            if self.redis:
                self.redis.hset(
                    f"video_project:{project.project_id}",
                    mapping={"status": "failed", "error": str(e)}
                )
            else:
                project.status = "failed"
    
    async def _adjust_consistency(self, clip_paths: list, style_guide: dict) -> list:
        """Apply color grading and consistency adjustments"""
        adjusted = []
        
        for i, clip in enumerate(clip_paths):
            output = self.output_dir / f"adjusted_{i:03d}.mp4"
            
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
        if len(clips) == 1:
            return str(clips[0])
        
        output = self.output_dir / "transitioned.mp4"
        
        # Build filter for transitions
        inputs = " ".join([f'-i "{c}"' for c in clips])
        
        filter_parts = []
        cumulative_offset = 0
        
        for i in range(len(clips) - 1):
            # Get clip duration
            probe_cmd = f'ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "{clips[i]}"'
            result = subprocess.run(probe_cmd, shell=True, capture_output=True, text=True)
            clip_duration = float(result.stdout.strip()) if result.stdout.strip() else 10.0
            
            offset = cumulative_offset + clip_duration - duration
            
            if i == 0:
                filter_parts.append(
                    f"[0:v][1:v]xfade=transition={transition}:duration={duration}:offset={offset}[v1]"
                )
            else:
                filter_parts.append(
                    f"[v{i}][{i+1}:v]xfade=transition={transition}:duration={duration}:offset={offset}[v{i+1}]"
                )
            
            cumulative_offset = offset
        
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
    
    async def start(self, run_once: bool = False):
        """Start the production pipeline"""
        logger.info(f"Starting pipeline with {self.max_workers} workers...")
        
        if run_once:
            # Process all pending jobs once
            while True:
                job = self.get_next_job()
                if not job:
                    break
                await self.worker(0).__anext__()
        else:
            # Run continuous workers
            workers = [
                asyncio.create_task(self.worker(i))
                for i in range(self.max_workers)
            ]
            await asyncio.gather(*workers)
    
    async def process_single_job(self, job: VideoJob) -> dict:
        """Process a single job synchronously and return result"""
        self.submit_job(job)
        
        # Process immediately
        try:
            api = self.get_api(job.api_provider)
            result = await asyncio.to_thread(
                api.generate,
                prompt=job.prompt,
                duration=job.duration
            )
            
            local_path = await self._download_video(result["video_url"], f"{job.job_id}.mp4")
            
            return {
                "status": "completed",
                "job_id": job.job_id,
                "video_url": local_path
            }
        except Exception as e:
            return {
                "status": "failed",
                "job_id": job.job_id,
                "error": str(e)
            }
    
    def get_stats(self) -> dict:
        """Get pipeline statistics"""
        if self.redis:
            return {
                "pending_jobs": self.redis.zcard("video_jobs:pending") or 0,
                "active_workers": self.max_workers,
                "completed_today": int(self.redis.get("stats:completed_today") or 0),
                "failed_today": int(self.redis.get("stats:failed_today") or 0)
            }
        else:
            return {
                "pending_jobs": len(self._pending_queue),
                "active_workers": self.max_workers,
                "total_jobs": len(self._jobs),
                "total_projects": len(self._projects)
            }
