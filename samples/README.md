# Sample Files

This folder contains demo files for testing the Multimodal AI Application.

## Available Samples

| File | Type | Description |
|------|------|-------------|
| `demo_image.jpg` | Image | Sunset over ocean with lighthouse |
| `demo_audio.wav` | Audio | Sample audio for transcription testing |

## Usage

```bash
# Test with demo image
python main.py --image samples/demo_image.jpg --text "Describe this image"

# Test with demo audio
python main.py --audio samples/demo_audio.wav

# Test both
python main.py --image samples/demo_image.jpg --audio samples/demo_audio.wav --text "What do you see and hear?"
```

## Adding Your Own Samples

Place your test files here:
- **Images**: `.jpg`, `.png`, `.jpeg`, `.webp`
- **Audio**: `.wav`, `.mp3`, `.m4a`, `.ogg`
- **Video**: `.mp4`, `.mov`, `.avi`, `.webm`
