"""
Test script for Edge TTS integration with multi-language support
"""
import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from assistant.services.tts_service import tts_service


async def test_language_detection():
    """Test automatic language detection"""
    print("=== Testing Language Detection ===\n")
    
    test_cases = [
        ("Hello, how are you?", "en"),
        ("नमस्ते, आप कैसे हैं?", "hi"),
        ("નમસ્તે, તમે કેમ છો?", "gu"),
    ]
    
    for text, expected_lang in test_cases:
        detected = tts_service.detect_language(text)
        status = "✓" if detected == expected_lang else "✗"
        print(f"{status} Text: {text}")
        print(f"  Expected: {expected_lang}, Detected: {detected}\n")


async def test_tts_generation():
    """Test TTS generation for different languages"""
    print("\n=== Testing TTS Generation ===\n")
    
    test_cases = [
        ("Hello, this is a test.", "en"),
        ("नमस्ते, यह एक परीक्षण है।", "hi"),
        ("નમસ્તે, આ એક પરીક્ષણ છે.", "gu"),
    ]
    
    for text, lang in test_cases:
        try:
            print(f"Generating audio for: {text}")
            audio_data, audio_format = await tts_service.generate_speech(text)
            print(f"  ✓ Success! Format: {audio_format}, Size: {len(audio_data)} bytes\n")
        except Exception as e:
            print(f"  ✗ Failed: {e}\n")


async def main():
    """Run all tests"""
    print("=" * 60)
    print("Edge TTS Multi-Language Test Suite")
    print("=" * 60 + "\n")
    
    await test_language_detection()
    await test_tts_generation()
    
    print("=" * 60)
    print("Tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
