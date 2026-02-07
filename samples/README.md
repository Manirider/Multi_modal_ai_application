# Sample Files

This directory contains sample files for testing the Multimodal AI Application.

## Available Samples

| File | Type | Description |
|------|------|-------------|
| `demo_image.png` | Image | Sample image for vision testing |
| `demo_audio.wav` | Audio | Sample audio for transcription testing |

## Usage

### CLI
```bash
python main.py --image samples/demo_image.png --text "Describe this image"
python main.py --audio samples/demo_audio.wav
```

### API
```bash
curl -X POST "http://localhost:8000/api/caption" -F "image=@samples/demo_image.png"
curl -X POST "http://localhost:8000/api/transcribe" -F "audio=@samples/demo_audio.wav"
```

## Creating Your Own Samples

- **Images**: JPG, PNG, WEBP (max 20MB)
- **Audio**: WAV, MP3, M4A (max 50MB)
- **Video**: MP4, MOV, AVI (max 100MB)
