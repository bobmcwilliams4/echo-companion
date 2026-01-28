"""
ECHO Companion - Image Generation Service
Generates images using ComfyUI API with Stable Diffusion
"""
from __future__ import annotations

import asyncio
import json
import uuid
from pathlib import Path
from typing import Optional

import aiohttp
from loguru import logger

from app.core.config import settings
from app.schemas.generation import ImageGenerationRequest, ImageGenerationResult, JobStatus


class ImageGenerator:
    """Handles image generation via ComfyUI API."""
    
    def __init__(self):
        self.api_url = settings.COMFYUI_API_URL
        self.output_dir = settings.IMAGE_OUTPUT_DIR
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Default workflow template
        self.workflow_template = self._load_workflow_template()
    
    def _load_workflow_template(self) -> dict:
        """Load the ComfyUI workflow template."""
        template_path = Path(__file__).parent / "workflows" / "txt2img_sdxl.json"
        if template_path.exists():
            return json.loads(template_path.read_text())
        
        # Default minimal workflow
        return {
            "3": {
                "class_type": "KSampler",
                "inputs": {
                    "seed": 0,
                    "steps": 30,
                    "cfg": 7.0,
                    "sampler_name": "euler",
                    "scheduler": "normal",
                    "denoise": 1.0,
                    "model": ["4", 0],
                    "positive": ["6", 0],
                    "negative": ["7", 0],
                    "latent_image": ["5", 0]
                }
            },
            "4": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "sd_xl_base_1.0.safetensors"}},
            "5": {"class_type": "EmptyLatentImage", "inputs": {"width": 1024, "height": 1024, "batch_size": 1}},
            "6": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["4", 1]}},
            "7": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["4", 1]}},
            "8": {"class_type": "VAEDecode", "inputs": {"samples": ["3", 0], "vae": ["4", 2]}},
            "9": {"class_type": "SaveImage", "inputs": {"filename_prefix": "echo_", "images": ["8", 0]}}
        }
    
    async def generate_image(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        """Generate an image using ComfyUI."""
        job_id = str(uuid.uuid4())
        logger.info(f"Starting image generation job {job_id}")
        
        try:
            # Build workflow
            workflow = self._build_workflow(request)
            
            # Queue prompt
            prompt_id = await self._queue_prompt(workflow)
            
            # Wait for completion
            output = await self._wait_for_completion(prompt_id)
            
            if output:
                image_url = await self._process_output(output, job_id)
                
                return ImageGenerationResult(
                    job_id=job_id,
                    status=JobStatus.COMPLETED,
                    image_url=image_url,
                    width=request.width,
                    height=request.height,
                    seed=request.seed,
                )
            else:
                return ImageGenerationResult(
                    job_id=job_id,
                    status=JobStatus.FAILED,
                    error_message="No output generated",
                )
                
        except Exception as e:
            logger.error(f"Image generation failed: {e}")
            return ImageGenerationResult(
                job_id=job_id,
                status=JobStatus.FAILED,
                error_message=str(e),
            )
    
    def _build_workflow(self, request: ImageGenerationRequest) -> dict:
        """Build ComfyUI workflow from request."""
        workflow = json.loads(json.dumps(self.workflow_template))
        
        # Update prompt
        workflow["6"]["inputs"]["text"] = request.prompt
        workflow["7"]["inputs"]["text"] = request.negative_prompt or "blurry, bad quality, worst quality"
        
        # Update dimensions
        workflow["5"]["inputs"]["width"] = request.width
        workflow["5"]["inputs"]["height"] = request.height
        
        # Update sampler settings
        workflow["3"]["inputs"]["seed"] = request.seed or 0
        workflow["3"]["inputs"]["steps"] = request.steps
        workflow["3"]["inputs"]["cfg"] = request.cfg_scale
        
        return workflow
    
    async def _queue_prompt(self, workflow: dict) -> str:
        """Queue prompt in ComfyUI."""
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.api_url}/prompt",
                json={"prompt": workflow},
            ) as resp:
                if resp.status != 200:
                    raise RuntimeError(f"Failed to queue prompt: {resp.status}")
                data = await resp.json()
                return data["prompt_id"]
    
    async def _wait_for_completion(self, prompt_id: str, timeout: int = 300) -> Optional[dict]:
        """Wait for generation to complete."""
        async with aiohttp.ClientSession() as session:
            for _ in range(timeout):
                async with session.get(f"{self.api_url}/history/{prompt_id}") as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        if prompt_id in data:
                            return data[prompt_id].get("outputs")
                await asyncio.sleep(1)
        return None
    
    async def _process_output(self, output: dict, job_id: str) -> str:
        """Process and save the generated image."""
        for node_id, node_output in output.items():
            if "images" in node_output:
                image_info = node_output["images"][0]
                filename = image_info["filename"]
                
                # Download from ComfyUI
                async with aiohttp.ClientSession() as session:
                    async with session.get(f"{self.api_url}/view?filename={filename}") as resp:
                        image_data = await resp.read()
                
                # Save locally
                output_path = self.output_dir / f"{job_id}.png"
                output_path.write_bytes(image_data)
                
                return str(output_path)
        
        raise RuntimeError("No images in output")
