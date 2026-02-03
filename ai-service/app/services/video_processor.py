import cv2
import numpy as np
from io import BytesIO
import tempfile
import os
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


class VideoProcessor:
    """视频处理器"""
    
    async def extract_keyframes(
        self,
        video_bytes: bytes,
        count: int = 10,
        method: str = "uniform"
    ) -> List[Dict]:
        """
        提取视频关键帧
        
        Args:
            video_bytes: 视频字节流
            count: 提取帧数
            method: 提取方法，uniform/motion/scene
        
        Returns:
            关键帧信息列表
        """
        # 保存临时文件
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
            tmp_file.write(video_bytes)
            tmp_path = tmp_file.name
        
        try:
            # 打开视频
            cap = cv2.VideoCapture(tmp_path)
            if not cap.isOpened():
                raise ValueError("无法打开视频文件")
            
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            duration = total_frames / fps if fps > 0 else 0
            
            keyframes = []
            
            if method == "uniform":
                # 均匀采样
                keyframes = self._extract_uniform(cap, total_frames, count, fps)
            elif method == "motion":
                # 基于运动检测
                keyframes = self._extract_by_motion(cap, total_frames, count, fps)
            elif method == "scene":
                # 基于场景变化
                keyframes = self._extract_by_scene(cap, total_frames, count, fps)
            else:
                # 默认均匀采样
                keyframes = self._extract_uniform(cap, total_frames, count, fps)
            
            cap.release()
            return keyframes
            
        finally:
            # 清理临时文件
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def _extract_uniform(
        self,
        cap: cv2.VideoCapture,
        total_frames: int,
        count: int,
        fps: float
    ) -> List[Dict]:
        """均匀采样提取关键帧"""
        keyframes = []
        step = max(1, total_frames // count)
        
        for i in range(0, total_frames, step):
            if len(keyframes) >= count:
                break
            
            cap.set(cv2.CAP_PROP_POS_FRAMES, i)
            ret, frame = cap.read()
            
            if ret:
                # 评估帧质量
                quality = self._assess_frame_quality(frame)
                
                # 保存帧
                frame_path = self._save_frame(frame, i)
                
                keyframes.append({
                    "frameIndex": i,
                    "timestamp": i / fps if fps > 0 else 0,
                    "imagePath": frame_path,
                    "quality": quality
                })
        
        return keyframes
    
    def _extract_by_motion(
        self,
        cap: cv2.VideoCapture,
        total_frames: int,
        count: int,
        fps: float
    ) -> List[Dict]:
        """基于运动检测提取关键帧"""
        # TODO: 实现运动检测算法
        # 计算相邻帧差异，选择差异最大的帧
        return self._extract_uniform(cap, total_frames, count, fps)
    
    def _extract_by_scene(
        self,
        cap: cv2.VideoCapture,
        total_frames: int,
        count: int,
        fps: float
    ) -> List[Dict]:
        """基于场景变化提取关键帧"""
        # TODO: 实现场景检测算法
        return self._extract_uniform(cap, total_frames, count, fps)
    
    def _assess_frame_quality(self, frame: np.ndarray) -> float:
        """评估帧质量（清晰度）"""
        # 使用拉普拉斯算子评估清晰度
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        # 归一化到0-1
        quality = min(1.0, laplacian_var / 1000.0)
        return quality
    
    def _save_frame(self, frame: np.ndarray, frame_index: int) -> str:
        """保存帧到临时文件"""
        temp_dir = tempfile.gettempdir()
        frame_path = os.path.join(temp_dir, f"frame_{frame_index}.jpg")
        cv2.imwrite(frame_path, frame)
        return frame_path

