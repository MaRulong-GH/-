from fastapi import APIRouter, File, UploadFile, HTTPException
from app.services.video_processor import VideoProcessor
from app.core.config import settings

router = APIRouter()
video_processor = VideoProcessor()


@router.post("/keyframes")
async def extract_keyframes(
    file: UploadFile = File(...),
    count: int = 10
):
    """
    提取视频关键帧
    
    Args:
        file: 视频文件
        count: 提取帧数，默认10，范围5-10
    
    Returns:
        关键帧信息列表
    """
    try:
        # 验证参数
        if count < settings.KEYFRAME_MIN_COUNT or count > settings.KEYFRAME_MAX_COUNT:
            raise HTTPException(
                status_code=400,
                detail=f"帧数必须在{settings.KEYFRAME_MIN_COUNT}-{settings.KEYFRAME_MAX_COUNT}之间"
            )
        
        if file.content_type not in settings.ALLOWED_VIDEO_TYPES:
            raise HTTPException(status_code=400, detail="不支持的视频格式")
        
        # 读取文件内容
        contents = await file.read()
        
        # 提取关键帧
        keyframes = await video_processor.extract_keyframes(contents, count)
        
        return {
            "code": 200,
            "data": {
                "keyframes": keyframes,
                "extractedCount": len(keyframes)
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"关键帧提取失败: {str(e)}")

