"""
TTS Service - Text-to-Speech using Edge TTS with multi-language support
"""
import asyncio
import base64
import io
import re
from typing import Optional
import edge_tts


class TTSService:
    """Service for converting text to speech using Edge TTS"""
    
    # Voice mapping for different languages
    VOICE_MAP = {
        "en": "en-US-AriaNeural",      # English (US) - Female voice
        "hi": "hi-IN-SwaraNeural",     # Hindi (India) - Female voice
        "gu": "gu-IN-DhwaniNeural"     # Gujarati (India) - Female voice
    }
    
    def __init__(self):
        """Initialize TTS service"""
        pass
    
    def detect_language(self, text: str) -> str:
        """
        Detect language from text based on character ranges and common words.
        
        Args:
            text: Input text to analyze
            
        Returns:
            Language code: 'en', 'hi', or 'gu'
        """
        # Remove whitespace and punctuation for analysis
        clean_text = re.sub(r'[^\w\s]', '', text.lower())
        
        # Count characters in different scripts
        devanagari_count = len(re.findall(r'[\u0900-\u097F]', clean_text))  # Hindi
        gujarati_count = len(re.findall(r'[\u0A80-\u0AFF]', clean_text))    # Gujarati
        latin_count = len(re.findall(r'[a-zA-Z]', clean_text))              # English
        
        # Determine language based on character counts
        if gujarati_count > devanagari_count and gujarati_count > latin_count:
            return "gu"
        elif devanagari_count > latin_count:
            return "hi"
        
        # Check for Romanized Hindi (Hindi written in Latin script)
        # Common Hindi words that often appear in Romanized Hindi
        hindi_keywords = [
            'namaste', 'kaise', 'aapki', 'aapka', 'kya', 'hai', 'hain', 'mein', 
            'chahiye', 'madad', 'karenge', 'karo', 'karo', 'batao', 'bolo',
            'acha', 'theek', 'sahi', 'nahi', 'haan', 'ji', 'sir', 'aur',
            'isko', 'usko', 'yeh', 'woh', 'apna', 'apni', 'humne', 'unhone',
            'website', 'button', 'color', 'change', 'update', 'add', 'remove',
            'bahut', 'accha', 'sundar', 'badiya', 'dhanyavaad', 'shukriya',
            'krdo', 'krde', 'krna', 'krte', 'kar', 'kr', 'karna', 'krke'
        ]
        
        words = clean_text.split()
        hindi_word_count = sum(1 for word in words if word in hindi_keywords)
        
        # If more than 20% of words are Hindi keywords, treat as Hindi
        if len(words) > 0 and (hindi_word_count / len(words)) >= 0.15:
            print(f"DEBUG TTS: Detected Romanized Hindi ({hindi_word_count}/{len(words)} Hindi words)")
            return "hi"
        
        return "en"
    
    def _clean_text_for_tts(self, text: str) -> str:
        """
        Clean text for TTS - remove emojis, markdown, and special characters.
        
        Args:
            text: Raw text that may contain emojis/special chars
            
        Returns:
            Cleaned text safe for TTS
        """
        # Remove emojis (Unicode emoji ranges)
        emoji_pattern = re.compile("["
            u"\U0001F600-\U0001F64F"  # emoticons
            u"\U0001F300-\U0001F5FF"  # symbols & pictographs
            u"\U0001F680-\U0001F6FF"  # transport & map symbols
            u"\U0001F1E0-\U0001F1FF"  # flags
            u"\U00002702-\U000027B0"  # dingbats
            u"\U000024C2-\U0001F251"  # misc symbols
            u"\U0001f926-\U0001f937"  # additional
            u"\U00010000-\U0010ffff"  # supplementary
            "]+", flags=re.UNICODE)
        
        clean_text = emoji_pattern.sub('', text)
        
        # Remove markdown formatting
        clean_text = re.sub(r'\*\*([^*]+)\*\*', r'\1', clean_text)  # Bold
        clean_text = re.sub(r'\*([^*]+)\*', r'\1', clean_text)      # Italic
        clean_text = re.sub(r'`([^`]+)`', r'\1', clean_text)        # Code
        clean_text = re.sub(r'#{1,6}\s*', '', clean_text)            # Headers
        
        # Remove special symbols that cause issues
        clean_text = re.sub(r'[✅❌🎯⚠️✓✗●○■□▪▫★☆➔→←↑↓]', '', clean_text)
        
        # Remove multiple spaces
        clean_text = re.sub(r'\s+', ' ', clean_text).strip()
        
        return clean_text
    
    async def generate_speech(
        self,
        text: str,
        language: Optional[str] = None,
        voice: Optional[str] = None
    ) -> tuple[str, str]:
        """
        Convert text to speech using Edge TTS.
        
        Args:
            text: Text to convert to speech
            language: Language code ('en', 'hi', 'gu'). If None, auto-detect.
            voice: Specific voice to use. If None, use default for language.
            
        Returns:
            Tuple of (base64_encoded_audio, audio_format)
        """
        try:
            # Auto-detect language if not provided
            if not language:
                language = self.detect_language(text)
            
            # Get voice for the language
            if not voice:
                voice = self.VOICE_MAP.get(language, self.VOICE_MAP["en"])
            
            # Clean text - remove emojis and special characters that edge-tts can't handle
            clean_text = self._clean_text_for_tts(text)
            
            print(f"DEBUG TTS: Original text: {text[:100]}...")
            print(f"DEBUG TTS: Cleaned text: {clean_text[:100]}...")
            print(f"DEBUG TTS: Using voice: {voice}, language: {language}")
            
            if not clean_text.strip():
                raise Exception("No speakable text after cleaning")
            
            # Try with detected language voice first, fallback to English if fails
            voices_to_try = [voice]
            if voice != self.VOICE_MAP["en"]:
                voices_to_try.append(self.VOICE_MAP["en"])  # Add English as fallback
            
            last_error = None
            for try_voice in voices_to_try:
                try:
                    print(f"DEBUG TTS: Trying voice: {try_voice}")
                    
                    # Create TTS communicate object
                    communicate = edge_tts.Communicate(clean_text, try_voice)
                    
                    # Generate audio and collect chunks
                    audio_chunks = []
                    async for chunk in communicate.stream():
                        if chunk["type"] == "audio":
                            audio_chunks.append(chunk["data"])
                    
                    if not audio_chunks:
                        raise Exception("No audio chunks received")
                    
                    # Combine all audio chunks
                    audio_data = b"".join(audio_chunks)
                    
                    # Encode to base64
                    base64_audio = base64.b64encode(audio_data).decode('utf-8')
                    
                    print(f"DEBUG TTS: ✅ Audio generated successfully with {try_voice}")
                    return base64_audio, "mp3"
                    
                except Exception as voice_error:
                    print(f"DEBUG TTS: Voice {try_voice} failed: {voice_error}")
                    last_error = voice_error
                    continue
            
            # All voices failed
            raise Exception(f"All TTS voices failed. Last error: {last_error}")
            
        except Exception as e:
            raise Exception(f"TTS generation failed: {str(e)}")
    
    async def generate_speech_sync(
        self,
        text: str,
        language: Optional[str] = None,
        voice: Optional[str] = None
    ) -> tuple[str, str]:
        """
        Synchronous wrapper for generate_speech.
        
        Args:
            text: Text to convert to speech
            language: Language code ('en', 'hi', 'gu'). If None, auto-detect.
            voice: Specific voice to use. If None, use default for language.
            
        Returns:
            Tuple of (base64_encoded_audio, audio_format)
        """
        return await self.generate_speech(text, language, voice)


# Global TTS service instance
tts_service = TTSService()
