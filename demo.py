

import os
import sys
import time
from pathlib import Path


SAMPLE_IMAGE = "samples/demo_image.jpg"
SAMPLE_AUDIO = "samples/demo_audio.wav"


def print_header(text: str):
    """Print a formatted header."""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)


def print_step(step: int, text: str):
    """Print a numbered step."""
    print(f"\n[Step {step}] {text}")
    print("-" * 50)


def demo_text_only():
    
    print_header("Demo 1: Text-Only Query")
    
    from main import run
    
    query = "Explain the concept of multimodal AI in simple terms."
    print(f"Input Text: {query}\n")
    
    print("Processing...")
    response = run(text=query)
    
    print(f"\nResponse:\n{response}")
    return response


def demo_image_and_text():
    
    print_header("Demo 2: Image + Text Query")
    
    from main import run
    
    if not os.path.exists(SAMPLE_IMAGE):
        print(f"[Warning] Sample image not found at {SAMPLE_IMAGE}")
        print("Skipping image+text demo...")
        return None
    
    query = "What is happening in this image? Describe it in detail."
    print(f"Image: {SAMPLE_IMAGE}")
    print(f"Query: {query}\n")
    
    print("Processing...")
    response = run(text=query, image_path=SAMPLE_IMAGE)
    
    print(f"\nResponse:\n{response}")
    return response


def demo_audio_transcription():
   
    print_header("Demo 3: Audio Transcription")
    
    from audio import transcribe_audio
    
    if not os.path.exists(SAMPLE_AUDIO):
        print(f"[Warning] Sample audio not found at {SAMPLE_AUDIO}")
        print("Skipping audio demo...")
        return None
    
    print(f"Audio File: {SAMPLE_AUDIO}\n")
    
    print("Transcribing...")
    transcription = transcribe_audio(SAMPLE_AUDIO)
    
    print(f"\nTranscription:\n{transcription}")
    return transcription


def demo_multimodal_full():
    
    print_header("Demo 4: Full Multimodal Processing")
    
    from main import get_pipeline
    
    has_image = os.path.exists(SAMPLE_IMAGE)
    has_audio = os.path.exists(SAMPLE_AUDIO)
    
    if not has_image and not has_audio:
        print("No sample files available. Using text-only mode.")
        query = "What are the key benefits of multimodal AI systems?"
        print(f"Query: {query}\n")
        
        pipeline = get_pipeline()
        result = pipeline.process(text=query)
        
        print(f"\nResponse:\n{result['response']}")
        return result
    
    query = "Based on all the information provided, give me a comprehensive analysis."
    
    print(f"Text Input: {query}")
    if has_image:
        print(f"Image: {SAMPLE_IMAGE}")
    if has_audio:
        print(f"Audio: {SAMPLE_AUDIO}")
    print()
    
    print("Processing all modalities...")
    pipeline = get_pipeline()
    result = pipeline.process(
        text=query,
        image_path=SAMPLE_IMAGE if has_image else None,
        audio_path=SAMPLE_AUDIO if has_audio else None
    )
    
    print(f"\nModalities Processed: {', '.join(result['modalities_processed'])}")
    
    if result.get('image_analysis'):
        print(f"\nImage Analysis:\n{result['image_analysis']}")
    
    if result.get('audio_transcription'):
        print(f"\nAudio Transcription:\n{result['audio_transcription']}")
    
    print(f"\nFinal Response:\n{result['response']}")
    
    return result


def demo_image_captioning():
    
    print_header("Demo 5: Image Captioning")
    
    from vision import get_image_processor
    
    if not os.path.exists(SAMPLE_IMAGE):
        print(f"[Warning] Sample image not found at {SAMPLE_IMAGE}")
        print("Skipping captioning demo...")
        return None
    
    print(f"Image: {SAMPLE_IMAGE}\n")
    
    processor = get_image_processor()
    
    print("Generating caption...")
    caption = processor.generate_caption(SAMPLE_IMAGE)
    print(f"\nCaption: {caption}")
    
    print("\nGenerating detailed analysis...")
    detailed = processor.get_detailed_description(SAMPLE_IMAGE)
    print(f"\nDetailed Description:")
    for i, desc in enumerate(detailed['descriptions'], 1):
        print(f"  {i}. {desc}")
    
    return detailed


def run_all_demos():
    
    print("\n" + "=" * 70)
    print("  MULTIMODAL AI APPLICATION - DEMONSTRATION")
    print("=" * 70)
    print("\nThis demo showcases various multimodal AI capabilities.")
    print("Make sure you have a valid OPENAI_API_KEY in your .env file.\n")
    
    demos = [
        ("Text-Only Processing", demo_text_only),
        ("Image + Text Processing", demo_image_and_text),
        ("Audio Transcription", demo_audio_transcription),
        ("Image Captioning", demo_image_captioning),
        ("Full Multimodal Processing", demo_multimodal_full),
    ]
    
    results = {}
    
    for i, (name, demo_func) in enumerate(demos, 1):
        print(f"\n{'#' * 70}")
        print(f"# Running Demo {i}/{len(demos)}: {name}")
        print(f"{'#' * 70}")
        
        try:
            result = demo_func()
            results[name] = {"success": True, "result": result}
        except Exception as e:
            print(f"\n[Error] Demo failed: {e}")
            results[name] = {"success": False, "error": str(e)}
        
        time.sleep(1)
    
    print_header("DEMONSTRATION COMPLETE")
    print("\nResults Summary:")
    for name, result in results.items():
        status = "✓ Success" if result["success"] else "✗ Failed"
        print(f"  {name}: {status}")
    
    return results


def interactive_mode():
    
    print("\n" + "=" * 70)
    print("  MULTIMODAL AI - INTERACTIVE MODE")
    print("=" * 70)
    print("\nEnter your inputs. Leave blank to skip a modality.")
    print("Type 'quit' to exit.\n")
    
    from main import get_pipeline
    pipeline = get_pipeline()
    
    while True:
        print("-" * 50)
        
        text = input("Text input (or 'quit'): ").strip()
        if text.lower() == 'quit':
            break
        text = text if text else None
        
        image_path = input("Image path (or blank): ").strip()
        image_path = image_path if image_path and os.path.exists(image_path) else None
        
        audio_path = input("Audio path (or blank): ").strip()
        audio_path = audio_path if audio_path and os.path.exists(audio_path) else None
        
        if not any([text, image_path, audio_path]):
            print("\n[Error] At least one input is required.\n")
            continue
        
        print("\nProcessing...")
        result = pipeline.process(
            text=text,
            image_path=image_path,
            audio_path=audio_path
        )
        
        if "error" in result:
            print(f"\n[Error] {result['error']}\n")
        else:
            print(f"\n{'-' * 50}")
            print(f"Modalities: {', '.join(result['modalities_processed'])}")
            print(f"{'-' * 50}")
            print(f"\nResponse:\n{result['response']}\n")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Multimodal AI Demo")
    parser.add_argument(
        "--mode", "-m",
        choices=["all", "interactive", "text", "image", "audio", "full"],
        default="all",
        help="Demo mode to run"
    )
    
    args = parser.parse_args()
    
    try:
        if args.mode == "all":
            run_all_demos()
        elif args.mode == "interactive":
            interactive_mode()
        elif args.mode == "text":
            demo_text_only()
        elif args.mode == "image":
            demo_image_and_text()
        elif args.mode == "audio":
            demo_audio_transcription()
        elif args.mode == "full":
            demo_multimodal_full()
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user.")
    except Exception as e:
        print(f"\n[Error] Demo failed: {e}")
        sys.exit(1)
