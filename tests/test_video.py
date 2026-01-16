
import pytest
from unittest.mock import MagicMock, patch
from pathlib import Path

class TestVideoProcessor:
    @pytest.fixture
    def mock_cv2(self):
        with patch('video.processor.cv2') as mock:
            
            cap_mock = MagicMock()
            cap_mock.isOpened.return_value = True
            cap_mock.get.return_value = 100 
            cap_mock.read.return_value = (True, "fake_frame_data")
            mock.VideoCapture.return_value = cap_mock
            
            
            mock.CAP_PROP_FRAME_COUNT = 7
            mock.CAP_PROP_POS_FRAMES = 1
            
            yield mock

    @pytest.fixture
    def mock_moviepy(self):
        with patch('video.processor.VideoFileClip') as mock:
            clip_mock = MagicMock()
            clip_mock.audio.write_audiofile.return_value = None
            mock.return_value = clip_mock
            yield mock

    def test_process_video_success(self, mock_cv2, mock_moviepy):
        from video.processor import VideoProcessor
        
        processor = VideoProcessor(temp_dir="temp")
        
        dummy_video = Path("temp/test.mp4")
        dummy_video.parent.mkdir(exist_ok=True)
        dummy_video.touch()
        
        try:
            result = processor.process_video(str(dummy_video))
            
            assert "image_path" in result
            assert "audio_path" in result
            assert result["image_path"].endswith(".jpg")
            assert result["audio_path"].endswith(".wav")
            
            mock_cv2.VideoCapture.assert_called()
            mock_cv2.imwrite.assert_called()
            
            mock_moviepy.assert_called()
        finally:
            if dummy_video.exists():
                dummy_video.unlink()

    def test_process_video_no_audio(self, mock_cv2, mock_moviepy):
        mock_moviepy.return_value.audio = None
        
        from video.processor import VideoProcessor
        processor = VideoProcessor(temp_dir="temp")
        
        dummy_video = Path("temp/test_silent.mp4")
        dummy_video.touch()
        
        try:
            result = processor.process_video(str(dummy_video))
            assert result["audio_path"] is None
        finally:
            dummy_video.unlink()
