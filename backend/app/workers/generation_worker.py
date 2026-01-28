"""
ECHO Companion - Generation Worker
Redis-based job queue for image and video generation
"""
from __future__ import annotations

import asyncio
import json
import uuid
from datetime import datetime
from typing import Any, Callable, Optional

import redis.asyncio as redis
from loguru import logger

from app.core.config import settings
from app.schemas.generation import JobStatus, JobType


class JobQueue:
    """Redis-based job queue for generation tasks."""
    
    def __init__(self):
        self.redis: Optional[redis.Redis] = None
        self.queue_key = "echo:jobs:queue"
        self.status_key_prefix = "echo:jobs:status:"
        self.result_key_prefix = "echo:jobs:result:"
    
    async def connect(self) -> None:
        """Connect to Redis."""
        self.redis = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )
        logger.info("Connected to Redis")
    
    async def disconnect(self) -> None:
        """Disconnect from Redis."""
        if self.redis:
            await self.redis.close()
            logger.info("Disconnected from Redis")
    
    async def submit_image_job(
        self,
        user_id: str,
        params: dict[str, Any],
    ) -> str:
        """Submit an image generation job to the queue."""
        job_id = str(uuid.uuid4())
        
        job_data = {
            "job_id": job_id,
            "job_type": JobType.IMAGE.value,
            "user_id": user_id,
            "params": params,
            "created_at": datetime.utcnow().isoformat(),
            "status": JobStatus.QUEUED.value,
        }
        
        # Store job status
        await self.redis.set(
            f"{self.status_key_prefix}{job_id}",
            json.dumps(job_data),
            ex=86400,  # 24 hour expiry
        )
        
        # Add to queue
        await self.redis.rpush(self.queue_key, json.dumps(job_data))
        
        logger.info(f"Queued image job {job_id} for user {user_id}")
        return job_id
    
    async def submit_video_job(
        self,
        user_id: str,
        params: dict[str, Any],
    ) -> str:
        """Submit a video generation job to the queue."""
        job_id = str(uuid.uuid4())
        
        job_data = {
            "job_id": job_id,
            "job_type": JobType.VIDEO.value,
            "user_id": user_id,
            "params": params,
            "created_at": datetime.utcnow().isoformat(),
            "status": JobStatus.QUEUED.value,
        }
        
        await self.redis.set(
            f"{self.status_key_prefix}{job_id}",
            json.dumps(job_data),
            ex=86400,
        )
        
        await self.redis.rpush(self.queue_key, json.dumps(job_data))
        
        logger.info(f"Queued video job {job_id} for user {user_id}")
        return job_id
    
    async def get_job_status(self, job_id: str) -> Optional[dict]:
        """Get the status of a job."""
        data = await self.redis.get(f"{self.status_key_prefix}{job_id}")
        if data:
            return json.loads(data)
        return None
    
    async def update_job_status(
        self,
        job_id: str,
        status: JobStatus,
        progress: Optional[float] = None,
        error_message: Optional[str] = None,
    ) -> None:
        """Update job status."""
        job_data = await self.get_job_status(job_id)
        if job_data:
            job_data["status"] = status.value
            if progress is not None:
                job_data["progress"] = progress
            if error_message:
                job_data["error_message"] = error_message
            if status == JobStatus.PROCESSING:
                job_data["started_at"] = datetime.utcnow().isoformat()
            if status in (JobStatus.COMPLETED, JobStatus.FAILED):
                job_data["completed_at"] = datetime.utcnow().isoformat()
            
            await self.redis.set(
                f"{self.status_key_prefix}{job_id}",
                json.dumps(job_data),
                ex=86400,
            )
    
    async def set_job_result(self, job_id: str, result: dict) -> None:
        """Store job result."""
        await self.redis.set(
            f"{self.result_key_prefix}{job_id}",
            json.dumps(result),
            ex=86400,
        )
    
    async def get_job_result(self, job_id: str) -> Optional[dict]:
        """Get job result."""
        data = await self.redis.get(f"{self.result_key_prefix}{job_id}")
        if data:
            return json.loads(data)
        return None
    
    async def get_next_job(self, timeout: int = 5) -> Optional[dict]:
        """Get the next job from the queue (blocking)."""
        result = await self.redis.blpop(self.queue_key, timeout=timeout)
        if result:
            _, job_data = result
            return json.loads(job_data)
        return None
    
    async def get_user_jobs(
        self,
        user_id: str,
        limit: int = 20,
    ) -> list[dict]:
        """Get recent jobs for a user."""
        # This is a simplified implementation
        # In production, use a secondary index
        keys = await self.redis.keys(f"{self.status_key_prefix}*")
        jobs = []
        for key in keys[:100]:  # Limit scan
            data = await self.redis.get(key)
            if data:
                job = json.loads(data)
                if job.get("user_id") == user_id:
                    jobs.append(job)
        
        # Sort by created_at descending
        jobs.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return jobs[:limit]


class GenerationWorker:
    """Worker process that consumes jobs from the queue."""
    
    def __init__(self):
        self.queue = JobQueue()
        self.running = False
        self.handlers: dict[str, Callable] = {}
    
    def register_handler(
        self,
        job_type: JobType,
        handler: Callable,
    ) -> None:
        """Register a handler for a job type."""
        self.handlers[job_type.value] = handler
    
    async def start(self) -> None:
        """Start the worker."""
        await self.queue.connect()
        self.running = True
        logger.info("Generation worker started")
        
        while self.running:
            try:
                job = await self.queue.get_next_job(timeout=5)
                if job:
                    await self._process_job(job)
            except Exception as e:
                logger.error(f"Worker error: {e}")
                await asyncio.sleep(1)
    
    async def stop(self) -> None:
        """Stop the worker."""
        self.running = False
        await self.queue.disconnect()
        logger.info("Generation worker stopped")
    
    async def _process_job(self, job: dict) -> None:
        """Process a single job."""
        job_id = job["job_id"]
        job_type = job["job_type"]
        
        logger.info(f"Processing job {job_id} ({job_type})")
        
        # Update status
        await self.queue.update_job_status(job_id, JobStatus.PROCESSING)
        
        # Get handler
        handler = self.handlers.get(job_type)
        if not handler:
            await self.queue.update_job_status(
                job_id,
                JobStatus.FAILED,
                error_message=f"No handler for job type: {job_type}",
            )
            return
        
        try:
            # Execute handler
            result = await handler(job["params"])
            
            # Store result
            await self.queue.set_job_result(job_id, result)
            await self.queue.update_job_status(job_id, JobStatus.COMPLETED)
            
            logger.info(f"Job {job_id} completed")
            
        except Exception as e:
            logger.error(f"Job {job_id} failed: {e}")
            await self.queue.update_job_status(
                job_id,
                JobStatus.FAILED,
                error_message=str(e),
            )
