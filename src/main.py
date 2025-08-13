#!/usr/bin/env python3
"""
Random Words Application
Simple automatic word pronunciation
"""

import time
import random
import threading
import sys
import os
from word_manager import WordManager
from audio_manager import AudioManager
from config import Config

# Cross-platform keyboard input
try:
    import msvcrt  # Windows
    WINDOWS = True
except ImportError:
    import termios, tty  # Unix/Linux/Mac
    WINDOWS = False


def main():
    """Main application entry point"""
    config = Config()
    word_manager = WordManager(config)
    audio_manager = AudioManager(config)
    
    # Words are already loaded and synced in WordManager constructor
    if len(word_manager.words) == 0:
        print("No words found in database or input folder. Add .txt files to input/ folder.")
        return
    
    print(f"Total words in database: {len(word_manager.words)}")
    
    # Get settings
    word_count = config.get("words_per_session", 10)
    interval = config.get("playback_interval", 5)  # seconds
    
    # Check if manual mode (interval = 0)
    manual_mode = (interval == 0)
    
    if manual_mode:
        print(f"Manual mode: {word_count} random words")
        print("Press SPACE for next word, ENTER for translation, 'q' to quit\n")
    else:
        print(f"Auto mode: {word_count} random words every {interval} seconds")
        print("Press SPACE for next word, ENTER for translation, 'q' to quit\n")
    
    # Select random words
    selected_words = word_manager.get_random_words(word_count, "all")
    
    # Global variables for control
    next_word_requested = False
    translation_requested = False
    quit_requested = False
    
    def get_key():
        """Get single keypress without Enter"""
        if WINDOWS:
            return msvcrt.getch().decode('utf-8', errors='ignore')
        else:
            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.cbreak(fd)
                ch = sys.stdin.read(1)
                return ch
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

    def input_handler():
        """Handle keyboard input in separate thread"""
        nonlocal next_word_requested, translation_requested, quit_requested
        
        while not quit_requested:
            try:
                key = get_key()
                
                if key == ' ':
                    next_word_requested = True
                elif key == '\r' or key == '\n':  # Enter key
                    translation_requested = True
                elif key.lower() == 'q':
                    quit_requested = True
                    break
                    
            except (EOFError, KeyboardInterrupt):
                break
    
    # Start input handler thread
    input_thread = threading.Thread(target=input_handler, daemon=True)
    input_thread.start()
    
    try:
        word_index = 0
        
        while not quit_requested:
            # Get current word (cycle through selected words)
            word = selected_words[word_index % len(selected_words)]
            
            # Display word info
            translation_info = f" | {word.translation}" if word.translation else ""
            print(f"Playing: {word.text}{translation_info} (used: {word.times_used}, spoken: {word.times_spoken})")
            
            # Play the word
            audio_manager.speak_word(word.text, word.language)
            word_manager.mark_word_spoken(word)
            
            if manual_mode:
                # Wait for user input
                while not next_word_requested and not translation_requested and not quit_requested:
                    time.sleep(0.1)
                
                # Handle translation request
                if translation_requested and word.translation:
                    print(f"Translation: {word.translation}")
                    audio_manager.speak_word(word.translation, "ru")  # Russian TTS
                    word_manager.mark_translation_spoken(word)
                    translation_requested = False
                    
                    # Wait for next word after translation
                    while not next_word_requested and not quit_requested:
                        time.sleep(0.1)
                
                next_word_requested = False
                translation_requested = False
                word_index += 1
                
            else:
                # Auto mode with timer, but can be interrupted
                start_time = time.time()
                
                while time.time() - start_time < interval and not next_word_requested and not translation_requested and not quit_requested:
                    time.sleep(0.1)
                
                # Handle translation request in auto mode
                if translation_requested and word.translation:
                    print(f"Translation: {word.translation}")
                    audio_manager.speak_word(word.translation, "ru")
                    word_manager.mark_translation_spoken(word)
                    translation_requested = False
                    
                    # Brief pause after translation
                    time.sleep(1)
                
                next_word_requested = False
                translation_requested = False
                word_index += 1
                
    except KeyboardInterrupt:
        print("\nStopped by user")
        quit_requested = True
    except Exception as e:
        print(f"Error: {e}")
        quit_requested = True


if __name__ == "__main__":
    main()
