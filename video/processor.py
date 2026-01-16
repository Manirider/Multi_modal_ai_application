import os
import uuid
import logging
from pathlib import Path
from utils.exceptions import ImageProcessingError

logger = logging.getLogger(__name__)

def _get_imageio():
    
    try:
        import imageio.v3 as iio
        return iio
    except ImportError:
        raise ImageProcessingError(
            "imageio not installed. Please install with: pip install imageio[pyav]"
        )

class VideoProcessor:
    
    
    def __init__(self, temp_dir: str = "temp"):
        self.temp_dir = Path(temp_dir)
        self.temp_dir.mkdir(parents=True, exist_ok=True)
    
    def process_video(self, video_path: str) -> dict:
        
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video file not found: {video_path}")
            
        try:
            image_path = self._extract_key_frame(video_path)
            audio_path = self._extract_audio(video_path)
            
            return {
                "image_path": str(image_path),
                "audio_path": str(audio_path) if audio_path else None
            }
        except ImageProcessingError:
            raise
        except Exception as e:
            raise ImageProcessingError(f"Failed to process video: {str(e)}")

    def _extract_key_frame(self, video_path: str) -> Path:
        
        iio = _get_imageio()
        
        video_path_str = str(video_path)
        
        try:
            props = iio.improps(video_path_str, plugin="pyav")
            frame_count = props.shape[0] if hasattr(props, 'shape') and len(props.shape) > 0 else 50
        except:
            frame_count = 50
        
        middle_idx = max(0, frame_count // 2)
        
        try:
            frame = iio.imread(video_path_str, index=middle_idx, plugin="pyav")
        except:
            try:
                frame = iio.imread(video_path_str, index=0, plugin="pyav")
            except Exception as e:
                raise ImageProcessingError(f"Cannot read video frame: {str(e)}")
        
        output_filename = f"frame_{uuid.uuid4().hex[:8]}.jpg"
        output_path = self.temp_dir / output_filename
        
        iio.imwrite(str(output_path), frame)
        logger.info(f"Extracted frame saved to: {output_path}")
        
        return output_path

    def _extract_audio(self, video_path: str) -> Path:
        
        try:
            from moviepy.editor import VideoFileClip
            
            video = VideoFileClip(str(video_path))
            try:
                if video.audio is None:
                    logger.info("Video has no audio track")
                    return None
                
                output_filename = f"audio_{uuid.uuid4().hex[:8]}.wav"
                output_path = self.temp_dir / output_filename
                
                video.audio.write_audiofile(str(output_path), logger=None)
                logger.info(f"Extracted audio saved to: {output_path}")
                
                return output_path
            finally:
                video.close()
        except ImportError:
            logger.warning("MoviePy not available, skipping audio extraction")
            return None
        except Exception as e:
            logger.warning(f"Audio extraction failed: {e}")
            return None

_video_processor = None

def get_video_processor() -> VideoProcessor:
    
    global _video_processor
    if _video_processor is None:
        _video_processor = VideoProcessor()
    return _video_processor
