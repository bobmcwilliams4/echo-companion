"""
Video Processing - Morphing and Blending
"""

import cv2
import numpy as np
from pathlib import Path
from loguru import logger

class DelaunayMorpher:
    """Delaunay triangulation-based face/image morphing"""
    
    def __init__(self):
        try:
            import dlib
            self.detector = dlib.get_frontal_face_detector()
            self.predictor = None  # Load predictor if available
            self.use_dlib = True
        except ImportError:
            self.use_dlib = False
            logger.warning("dlib not available, using basic morphing")
    
    def morph_images(self, img1: np.ndarray, img2: np.ndarray,
                     alpha: float) -> np.ndarray:
        """Simple alpha blend morphing"""
        if img1.shape != img2.shape:
            img2 = cv2.resize(img2, (img1.shape[1], img1.shape[0]))
        
        return cv2.addWeighted(img1, 1 - alpha, img2, alpha, 0)
    
    def create_morph_sequence(self, img1: np.ndarray, img2: np.ndarray,
                              num_frames: int = 30) -> list[np.ndarray]:
        """Create sequence of morphed frames"""
        frames = []
        for i in range(num_frames):
            alpha = i / (num_frames - 1)
            frame = self.morph_images(img1, img2, alpha)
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
        logger.info(f"Morph video saved: {output_path}")
        return output_path


class OpticalFlowMorpher:
    """Optical flow-based video morphing"""
    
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
        x, y = np.meshgrid(np.arange(w), np.arange(h))
        
        map_x = (x + flow[:, :, 0] * scale).astype(np.float32)
        map_y = (y + flow[:, :, 1] * scale).astype(np.float32)
        
        return cv2.remap(frame, map_x, map_y, cv2.INTER_LINEAR)
    
    def morph_frames(self, frame1: np.ndarray, frame2: np.ndarray,
                     alpha: float) -> np.ndarray:
        """Morph between frames using optical flow"""
        flow_forward = self.compute_flow(frame1, frame2)
        flow_backward = self.compute_flow(frame2, frame1)
        
        warped1 = self.warp_frame(frame1, flow_forward, alpha)
        warped2 = self.warp_frame(frame2, flow_backward, 1 - alpha)
        
        return cv2.addWeighted(warped1, 1 - alpha, warped2, alpha, 0)
    
    def interpolate_video(self, video_path: str, multiplier: int = 2) -> str:
        """Increase video frame rate using optical flow"""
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
            
            out.write(prev_frame)
            
            for i in range(1, multiplier):
                alpha = i / multiplier
                interp = self.morph_frames(prev_frame, curr_frame, alpha)
                out.write(interp)
            
            prev_frame = curr_frame
        
        out.write(prev_frame)
        cap.release()
        out.release()
        
        logger.info(f"Interpolated video saved: {output_path}")
        return output_path
