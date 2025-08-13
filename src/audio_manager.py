"""
Audio Manager Module
Handles text-to-speech functionality and audio playback
"""

import os
from pathlib import Path
from typing import Optional
import hashlib


class AudioManager:
    """Manages text-to-speech and audio playback"""
    
    def __init__(self, config):
        self.config = config
        self.audio_cache_dir = Path("data/audio_cache")
        self.audio_cache_dir.mkdir(parents=True, exist_ok=True)
        self.tts_engine = None
        self._initialize_tts()
    
    def _initialize_tts(self):
        """Initialize text-to-speech engine"""
        try:
            # Try to use gTTS (Google Text-to-Speech)
            from gtts import gTTS
            self.tts_provider = "gtts"
            print("Using Google Text-to-Speech")
        except ImportError:
            try:
                # Fallback to pyttsx3 (offline TTS)
                import pyttsx3
                self.tts_engine = pyttsx3.init()
                self.tts_provider = "pyttsx3"
                print("Using pyttsx3 offline TTS")
            except ImportError:
                print("Warning: No TTS engine available. Install gtts or pyttsx3")
                self.tts_provider = None
    
    def generate_audio(self, text: str, language: str = "en") -> Optional[str]:
        """Generate audio file for given text"""
        if not self.tts_provider:
            print("No TTS engine available")
            return None
        
        # Create filename based on text hash
        text_hash = hashlib.md5(f"{text}_{language}".encode()).hexdigest()
        audio_file = self.audio_cache_dir / f"{text_hash}.mp3"
        
        # Return cached file if exists
        if audio_file.exists():
            return str(audio_file)
        
        try:
            if self.tts_provider == "gtts":
                return self._generate_with_gtts(text, language, audio_file)
            elif self.tts_provider == "pyttsx3":
                return self._generate_with_pyttsx3(text, audio_file)
        except Exception as e:
            print(f"Error generating audio: {e}")
            return None
    
    def _generate_with_gtts(self, text: str, language: str, audio_file: Path) -> str:
        """Generate audio using Google TTS"""
        from gtts import gTTS
        
        # Map common language codes
        lang_map = {
            "en": "en",
            "es": "es", 
            "fr": "fr",
            "de": "de",
            "it": "it",
            "ru": "ru",
            "zh": "zh",
            "ja": "ja",
            "ko": "ko"
        }
        
        tts_lang = lang_map.get(language.lower(), "en")
        
        tts = gTTS(text=text, lang=tts_lang, slow=False)
        tts.save(str(audio_file))
        
        return str(audio_file)
    
    def _generate_with_pyttsx3(self, text: str, audio_file: Path) -> str:
        """Generate audio using pyttsx3"""
        if not self.tts_engine:
            return None
        
        # Configure voice properties
        voices = self.tts_engine.getProperty('voices')
        if voices:
            self.tts_engine.setProperty('voice', voices[0].id)
        
        self.tts_engine.setProperty('rate', 150)  # Speaking rate
        self.tts_engine.setProperty('volume', 0.9)  # Volume level
        
        # Save to file
        self.tts_engine.save_to_file(text, str(audio_file))
        self.tts_engine.runAndWait()
        
        return str(audio_file)
    
    def play_audio(self, audio_file: str) -> bool:
        """Play audio file using pygame without opening external player"""
        if not audio_file or not os.path.exists(audio_file):
            print("Audio file not found")
            return False
        
        try:
            # Try pygame first (recommended for background playback)
            try:
                import pygame
                pygame.mixer.init()
                pygame.mixer.music.load(audio_file)
                pygame.mixer.music.play()
                
                # Wait for playback to complete
                while pygame.mixer.music.get_busy():
                    import time
                    time.sleep(0.1)
                
                return True
                
            except ImportError:
                # Fallback to playsound (also stays in background)
                try:
                    from playsound import playsound
                    playsound(audio_file, block=True)
                    return True
                    
                except ImportError:
                    # Last resort - pydub with simpleaudio
                    try:
                        from pydub import AudioSegment
                        from pydub.playback import play
                        
                        audio = AudioSegment.from_mp3(audio_file)
                        play(audio)
                        return True
                        
                    except ImportError:
                        print("No suitable audio playback library found")
                        print("Install: pip install pygame")
                        return False
                        
        except Exception as e:
            print(f"Error playing audio: {e}")
            return False
    
    def speak_word(self, text: str, language: str = "en") -> bool:
        """Generate and play audio for a word"""
        audio_file = self.generate_audio(text, language)
        if audio_file:
            return self.play_audio(audio_file)
        return False
    
    def clear_cache(self):
        """Clear audio cache directory"""
        try:
            for file in self.audio_cache_dir.glob("*.mp3"):
                file.unlink()
            print("Audio cache cleared")
        except Exception as e:
            print(f"Error clearing cache: {e}")
    
    def get_cache_size(self) -> int:
        """Get number of cached audio files"""
        return len(list(self.audio_cache_dir.glob("*.mp3")))

