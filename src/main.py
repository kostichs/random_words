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
import warnings
import signal

# Suppress pygame and other library warnings
warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'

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
    
    # Step 1: Language selection
    print("Choose language to practice:")
    languages = {
        "1": {"name": "German", "key": "german"},
        "2": {"name": "English", "key": "english"}, 
        "3": {"name": "Spanish", "key": "spanish"}
    }
    
    for key, lang in languages.items():
        print(f"{key}. {lang['name']}")
    print("Press 1, 2, or 3...")
    
    # Wait for language selection
    selected_language = "german"  # default
    while True:
        if WINDOWS:
            key = msvcrt.getch().decode('utf-8', errors='ignore')
        else:
            import sys, termios, tty
            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.cbreak(fd)
                key = sys.stdin.read(1)
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        
        if key in languages:
            selected_language = languages[key]["key"]
            print(f"\nSelected: {languages[key]['name']}")
            break
        else:
            print(f"Invalid key '{key}'. Press 1, 2, or 3...")
    
    # Initialize managers with selected language
    word_manager = WordManager(config, selected_language)
    audio_manager = AudioManager(config)
    
    # Words are already loaded and synced in WordManager constructor
    if len(word_manager.words) == 0:
        print(f"No words found for {selected_language}. Add .txt files to input/{selected_language}/ folder.")
        return
    
    # Show statistics
    stats = word_manager.get_statistics()
    print(f"Total words in database: {stats['total_words']} (learned: {stats['learned_words']}, unlearned: {stats['unlearned_words']}, priority: {stats['priority_words']}, avg score: {stats['avg_score']})")
    print()
    
    # Step 2: Mode selection
    print("Choose mode:")
    print("1. Manual mode (press keys to advance)")
    print("2. Auto mode (words play automatically)")
    print("Press 1 or 2 on keyboard...")
    
    # Wait for single key press
    while True:
        if WINDOWS:
            key = msvcrt.getch().decode('utf-8', errors='ignore')
        else:
            import sys, termios, tty
            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.cbreak(fd)
                key = sys.stdin.read(1)
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        
        if key == '1':
            manual_mode = True
            word_count = config.get("words_per_session", 30)
            interval = 0
            print(f"\nSelected: Manual mode with {word_count} words")
            break
        elif key == '2':
            manual_mode = False
            word_count = config.get("words_per_session", 50)
            interval = config.get("playback_interval", 30)
            print(f"\nSelected: Auto mode with {word_count} words every {interval} seconds")
            break
        else:
            print(f"Invalid key '{key}'. Press 1 or 2...")
    
    # Step 3: Translation direction
    print("\nChoose translation direction:")
    print("1. Foreign language to Russian (show foreign word, translate to Russian)")
    print("2. Russian to foreign language (show Russian translation, guess foreign word)")
    print("Press 1 or 2...")
    
    # Wait for translation direction choice
    reverse_translation = False
    while True:
        if WINDOWS:
            key = msvcrt.getch().decode('utf-8', errors='ignore')
        else:
            import sys, termios, tty
            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.cbreak(fd)
                key = sys.stdin.read(1)
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        
        if key == '1':
            reverse_translation = False
            print("\nSelected: Foreign language to Russian")
            break
        elif key == '2':
            reverse_translation = True
            print("\nSelected: Russian to foreign language")
            break
        else:
            print(f"Invalid key '{key}'. Press 1 or 2...")
    
    # Step 4: Word selection mode
    print("\nChoose word selection:")
    print("1. Specific number (10, 20, 50, etc.)")
    print("2. All words")
    print("3. Range (e.g., from word 1 to 50)")
    print("4. From specific word to end (e.g., from word 50 to end)")
    print("5. By knowledge score (worst known words first)")
    print("Press 1, 2, 3, 4, or 5...")
    
    # Wait for selection mode choice
    while True:
        if WINDOWS:
            key = msvcrt.getch().decode('utf-8', errors='ignore')
        else:
            import sys, termios, tty
            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.cbreak(fd)
                key = sys.stdin.read(1)
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        
        if key in ['1', '2', '3', '4', '5']:
            selection_mode = key
            break
        else:
            print(f"Invalid key '{key}'. Press 1, 2, 3, 4, or 5...")
    
    # Process selection based on choice
    selected_words = []
    selection_info = ""
    
    if selection_mode == '1':
        # Specific number
        print("\nEnter number of words (10, 20, 50, etc.):")
        while True:
            try:
                user_input = input().strip()
                count = int(user_input)
                if count <= 0:
                    print("Please enter a positive number:")
                    continue
                if count > len(word_manager.words):
                    count = len(word_manager.words)
                    print(f"Maximum available words: {count}")
                
                selected_words = word_manager.get_words_by_selection("count", count, None, reverse_translation)
                selection_info = f"{len(selected_words)} random words"
                break
            except ValueError:
                print("Please enter a valid number:")
            except KeyboardInterrupt:
                print("\nExiting...")
                return
    
    elif selection_mode == '2':
        # All words
        selected_words = word_manager.get_words_by_selection("all", None, None, reverse_translation)
        selection_info = f"all {len(selected_words)} words"
    
    elif selection_mode == '3':
        # Range
        print(f"\nTotal words available: {len(word_manager.words)}")
        print("Enter range (e.g., '1 50' for words 1 to 50):")
        while True:
            try:
                user_input = input().strip()
                parts = user_input.split()
                if len(parts) != 2:
                    print("Please enter two numbers separated by space (e.g., '1 50'):")
                    continue
                
                start_num = int(parts[0])
                end_num = int(parts[1])
                
                if start_num <= 0 or end_num <= 0:
                    print("Please enter positive numbers:")
                    continue
                if start_num > end_num:
                    print("Start number should be less than or equal to end number:")
                    continue
                if start_num > len(word_manager.words):
                    print(f"Start number cannot be greater than {len(word_manager.words)}:")
                    continue
                
                selected_words = word_manager.get_words_by_selection("range", start_num, end_num, reverse_translation)
                selection_info = f"words {start_num} to {min(end_num, len(word_manager.words))} ({len(selected_words)} words)"
                break
            except ValueError:
                print("Please enter valid numbers:")
            except KeyboardInterrupt:
                print("\nExiting...")
                return
    
    elif selection_mode == '4':
        # From start to end
        print(f"\nTotal words available: {len(word_manager.words)}")
        print("Enter starting word number (e.g., '50' for from word 50 to end):")
        while True:
            try:
                user_input = input().strip()
                start_num = int(user_input)
                
                if start_num <= 0:
                    print("Please enter a positive number:")
                    continue
                if start_num > len(word_manager.words):
                    print(f"Start number cannot be greater than {len(word_manager.words)}:")
                    continue
                
                selected_words = word_manager.get_words_by_selection("from_start", start_num, None, reverse_translation)
                selection_info = f"words {start_num} to {len(word_manager.words)} ({len(selected_words)} words)"
                break
            except ValueError:
                print("Please enter a valid number:")
            except KeyboardInterrupt:
                print("\nExiting...")
                return
    
    elif selection_mode == '5':
        # By knowledge score
        print("\nEnter number of words to study (sorted by lowest scores first):")
        while True:
            try:
                user_input = input().strip()
                count = int(user_input)
                if count <= 0:
                    print("Please enter a positive number:")
                    continue
                if count > len(word_manager.words):
                    count = len(word_manager.words)
                    print(f"Maximum available words: {count}")
                
                selected_words = word_manager.get_words_by_selection("by_score", count, None, reverse_translation)
                selection_info = f"{len(selected_words)} words by knowledge score (worst first)"
                break
            except ValueError:
                print("Please enter a valid number:")
            except KeyboardInterrupt:
                print("\nExiting...")
                return
    
    if not selected_words:
        print("No words selected. Exiting...")
        return
    
    # Shuffle selected words for random order (except for score-based selection)
    if selection_mode != '5':  # Don't shuffle score-based selection
        random.shuffle(selected_words)
        print(f"Words shuffled randomly for study session.")
    else:
        print(f"Words ordered by knowledge score (lowest first).")
    
    # Update controls text based on translation direction
    translation_control = "translation" if not reverse_translation else "answer"
    
    if manual_mode:
        print(f"\nManual mode: {selection_info}")
        print(f"Numpad Controls: 1 = skip | 2 = {translation_control} | 3 = mark as learned | 4 = toggle priority | 5 = remember (score+) | 6 = don't remember (score-) | 0 = quit\n")
    else:
        print(f"\nAuto mode: {selection_info} every {interval} seconds")
        print(f"Numpad Controls: 1 = skip | 2 = {translation_control} | 3 = mark as learned | 4 = toggle priority | 5 = remember (score+) | 6 = don't remember (score-) | 0 = quit\n")
    
    # Global variables for control
    next_word_requested = False
    translation_requested = False
    learned_requested = False
    priority_requested = False
    remember_requested = False
    dont_remember_requested = False
    quit_requested = False
    
    def get_key():
        """Get single keypress without Enter (non-blocking)"""
        if WINDOWS:
            # Use kbhit to check if key is available (non-blocking)
            if msvcrt.kbhit():
                key = msvcrt.getch()
                try:
                    return key.decode('utf-8', errors='ignore')
                except:
                    # Handle special keys
                    if key == b'\x03':  # Ctrl+C
                        return '\x03'
                    return ''
            return None
        else:
            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.cbreak(fd)
                # Make stdin non-blocking
                import fcntl
                fl = fcntl.fcntl(fd, fcntl.F_GETFL)
                fcntl.fcntl(fd, fcntl.F_SETFL, fl | os.O_NONBLOCK)
                try:
                    ch = sys.stdin.read(1)
                    return ch
                except IOError:
                    return None
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

    def signal_handler(signum, frame):
        """Handle Ctrl+C signal"""
        nonlocal quit_requested
        print("\n\nProgram interrupted by Ctrl+C. Exiting...")
        quit_requested = True
        # Give graceful exit a chance first
        time.sleep(0.5)
        if not quit_requested:
            os._exit(0)  # Force exit if graceful exit doesn't work
    
    # Set up signal handler for Ctrl+C
    signal.signal(signal.SIGINT, signal_handler)
    
    def input_handler():
        """Handle keyboard input in separate thread"""
        nonlocal next_word_requested, translation_requested, learned_requested, priority_requested, remember_requested, dont_remember_requested, quit_requested
        
        while not quit_requested:
            try:
                key = get_key()
                
                # If no key pressed, sleep briefly and continue
                if key is None:
                    time.sleep(0.05)
                    continue
                
                if key == '1':  # Next word
                    next_word_requested = True
                elif key == '2':  # Translation/Answer
                    translation_requested = True
                elif key == '3':  # Mark as learned
                    learned_requested = True
                elif key == '4':  # Toggle priority
                    priority_requested = True
                elif key == '5':  # Remember (increase score)
                    remember_requested = True
                elif key == '6':  # Don't remember (decrease score)
                    dont_remember_requested = True
                elif key == '0':  # Quit
                    print("\nExiting...")
                    quit_requested = True
                    break
                    
            except (EOFError, KeyboardInterrupt):
                print("\nExiting...")
                quit_requested = True
                break
            except Exception as e:
                # Handle Ctrl+C and other special keys
                if hasattr(e, 'args') and len(e.args) > 0:
                    if key == '\x03':  # Ctrl+C as backup exit
                        print("\nExiting...")
                        quit_requested = True
                        break
                # Don't spam errors, just continue
                time.sleep(0.1)
                continue
    
    # Start input handler thread
    input_thread = threading.Thread(target=input_handler, daemon=True)
    input_thread.start()
    
    try:
        word_index = 0
        
        while not quit_requested:
            # Check for quit request frequently
            if quit_requested:
                print("\nGracefully exiting...")
                break
                
            # Get current word (cycle through selected words)
            current_position = (word_index % len(selected_words)) + 1
            total_words = len(selected_words)
            word = selected_words[word_index % len(selected_words)]
            
            # Display word info based on translation direction
            priority_mark = "[PRIORITY]" if word.priority else ""
            learned_mark = "[LEARNED]" if word.learned else ""
            score_mark = f"[Score: {word.score}]"
            word_status = f"{priority_mark}{learned_mark}{score_mark} " if priority_mark or learned_mark or score_mark else ""
            progress_info = f"Word {current_position} of {total_words} - "
            
            if reverse_translation:
                # Show Russian translation first, let user guess foreign word
                displayed_text = word.translation if word.translation else "No translation available"
                print(f"{progress_info}{word_status}{displayed_text} (used: {word.times_used}, spoken: {word.times_spoken})")
                print(f"Guess the foreign word...")
                
                # Play Russian translation (non-blocking)
                try:
                    if not quit_requested:
                        audio_manager.speak_word_async(displayed_text, "ru")
                        word_manager.mark_translation_spoken(word)
                except Exception as e:
                    if not quit_requested:
                        print(f"Audio error: {e}")
                        print("Continuing without audio...")
            else:
                # Normal direction - show foreign word first (without translation)
                print(f"{progress_info}{word_status}{word.text} (used: {word.times_used}, spoken: {word.times_spoken})")
                print(f"Translate to Russian...")
                
                # Play the foreign word (non-blocking)
                try:
                    if not quit_requested:
                        language_code = word_manager.get_language_code()
                        audio_manager.speak_word_async(word.text, language_code)
                        word_manager.mark_word_spoken(word)
                except Exception as e:
                    if not quit_requested:
                        print(f"Audio error: {e}")
                        print("Continuing without audio...")
            
            if quit_requested:
                break
                
            if manual_mode:
                # Wait for user input
                while not next_word_requested and not translation_requested and not learned_requested and not priority_requested and not remember_requested and not dont_remember_requested and not quit_requested:
                    time.sleep(0.1)
                
                if quit_requested:
                    break
                
                # Handle learned request
                if learned_requested and not quit_requested:
                    # Stop current audio
                    audio_manager.stop_current_audio()
                    word_manager.mark_word_as_learned(word)
                    learned_requested = False
                    
                    # Check if there are still unlearned words
                    remaining_unlearned = [w for w in selected_words[word_index+1:] if not w.learned]
                    if not remaining_unlearned:
                        print("All remaining words in session are now learned. Session complete!")
                        break
                    
                    # Continue to next word
                    next_word_requested = True
                
                # Handle priority request
                if priority_requested and not quit_requested:
                    # Stop current audio
                    audio_manager.stop_current_audio()
                    word_manager.toggle_word_priority(word)
                    priority_requested = False
                    
                    # Continue to next word
                    next_word_requested = True
                
                # Handle remember request (increase score)
                if remember_requested and not quit_requested:
                    # Stop current audio
                    audio_manager.stop_current_audio()
                    word_manager.increase_word_score(word)
                    remember_requested = False
                    
                    # Continue to next word
                    next_word_requested = True
                
                # Handle don't remember request (decrease score)
                if dont_remember_requested and not quit_requested:
                    # Stop current audio
                    audio_manager.stop_current_audio()
                    word_manager.decrease_word_score(word)
                    dont_remember_requested = False
                    
                    # Continue to next word
                    next_word_requested = True
                    
                # Handle translation request
                if translation_requested and not quit_requested:
                    if reverse_translation:
                        # Show foreign word (reverse direction)
                        print(f"Answer: {word.text}")
                        try:
                            language_code = word_manager.get_language_code()
                            audio_manager.speak_word_async(word.text, language_code)
                            word_manager.mark_word_spoken(word)
                        except Exception as e:
                            if not quit_requested:
                                print(f"Answer audio error: {e}")
                    else:
                        # Show Russian translation (normal direction)
                        if word.translation:
                            print(f"Translation: {word.translation}")
                            try:
                                audio_manager.speak_word_async(word.translation, "ru")
                                word_manager.mark_translation_spoken(word)
                            except Exception as e:
                                if not quit_requested:
                                    print(f"Translation audio error: {e}")
                        else:
                            print("No translation available")
                    
                    translation_requested = False
                    
                    # Wait for next word after translation, but allow priority/learned/score changes
                    while not next_word_requested and not priority_requested and not learned_requested and not remember_requested and not dont_remember_requested and not quit_requested:
                        time.sleep(0.1)
                    
                    # Handle priority/learned requests after translation
                    if priority_requested and not quit_requested:
                        word_manager.toggle_word_priority(word)
                        priority_requested = False
                        
                        # Continue waiting for next word
                        while not next_word_requested and not quit_requested:
                            time.sleep(0.1)
                    
                    if learned_requested and not quit_requested:
                        word_manager.mark_word_as_learned(word)
                        learned_requested = False
                        
                        # Check if there are still unlearned words
                        remaining_unlearned = [w for w in selected_words[word_index+1:] if not w.learned]
                        if not remaining_unlearned:
                            print("All remaining words in session are now learned. Session complete!")
                            break
                        
                        # Continue to next word automatically
                        next_word_requested = True
                    
                    # Handle remember request after translation
                    if remember_requested and not quit_requested:
                        word_manager.increase_word_score(word)
                        remember_requested = False
                        
                        # Continue waiting for next word
                        while not next_word_requested and not quit_requested:
                            time.sleep(0.1)
                    
                    # Handle don't remember request after translation
                    if dont_remember_requested and not quit_requested:
                        word_manager.decrease_word_score(word)
                        dont_remember_requested = False
                        
                        # Continue waiting for next word
                        while not next_word_requested and not quit_requested:
                            time.sleep(0.1)
                
                # Stop any playing audio before moving to next word
                audio_manager.stop_current_audio()
                
                next_word_requested = False
                translation_requested = False
                learned_requested = False
                priority_requested = False
                remember_requested = False
                dont_remember_requested = False
                word_index += 1
                
            else:
                # Auto mode with timer, but can be interrupted
                start_time = time.time()
                
                while time.time() - start_time < interval and not next_word_requested and not translation_requested and not learned_requested and not priority_requested and not remember_requested and not dont_remember_requested and not quit_requested:
                    time.sleep(0.1)
                
                if quit_requested:
                    break
                
                # Handle learned request in auto mode
                if learned_requested and not quit_requested:
                    word_manager.mark_word_as_learned(word)
                    learned_requested = False
                    
                    # Check if there are still unlearned words
                    remaining_unlearned = [w for w in selected_words[word_index+1:] if not w.learned]
                    if not remaining_unlearned:
                        print("All remaining words in session are now learned. Session complete!")
                        break
                    
                    # Continue to next word
                    next_word_requested = True
                
                # Handle priority request in auto mode
                if priority_requested and not quit_requested:
                    word_manager.toggle_word_priority(word)
                    priority_requested = False
                    
                    # Continue to next word
                    next_word_requested = True
                
                # Handle remember request in auto mode
                if remember_requested and not quit_requested:
                    word_manager.increase_word_score(word)
                    remember_requested = False
                    
                    # Continue to next word
                    next_word_requested = True
                
                # Handle don't remember request in auto mode
                if dont_remember_requested and not quit_requested:
                    word_manager.decrease_word_score(word)
                    dont_remember_requested = False
                    
                    # Continue to next word
                    next_word_requested = True
                    
                # Handle translation request in auto mode
                if translation_requested and not quit_requested:
                    if reverse_translation:
                        # Show foreign word (reverse direction)
                        print(f"Answer: {word.text}")
                        try:
                            language_code = word_manager.get_language_code()
                            audio_manager.speak_word_async(word.text, language_code)
                            word_manager.mark_word_spoken(word)
                        except Exception as e:
                            if not quit_requested:
                                print(f"Answer audio error: {e}")
                    else:
                        # Show Russian translation (normal direction)
                        if word.translation:
                            print(f"Translation: {word.translation}")
                            try:
                                audio_manager.speak_word_async(word.translation, "ru")
                                word_manager.mark_translation_spoken(word)
                            except Exception as e:
                                if not quit_requested:
                                    print(f"Translation audio error: {e}")
                        else:
                            print("No translation available")
                    
                    translation_requested = False
                    
                    # Brief pause after translation, but allow priority/learned/score changes
                    start_pause = time.time()
                    while time.time() - start_pause < 1 and not priority_requested and not learned_requested and not remember_requested and not dont_remember_requested and not quit_requested:
                        time.sleep(0.1)
                    
                    # Handle priority/learned requests after translation in auto mode
                    if priority_requested and not quit_requested:
                        word_manager.toggle_word_priority(word)
                        priority_requested = False
                        
                        # Continue to next word automatically
                        next_word_requested = True
                    
                    if learned_requested and not quit_requested:
                        word_manager.mark_word_as_learned(word)
                        learned_requested = False
                        
                        # Check if there are still unlearned words
                        remaining_unlearned = [w for w in selected_words[word_index+1:] if not w.learned]
                        if not remaining_unlearned:
                            print("All remaining words in session are now learned. Session complete!")
                            break
                        
                        # Continue to next word automatically
                        next_word_requested = True
                    
                    # Handle remember request after translation in auto mode
                    if remember_requested and not quit_requested:
                        word_manager.increase_word_score(word)
                        remember_requested = False
                        
                        # Continue to next word automatically
                        next_word_requested = True
                    
                    # Handle don't remember request after translation in auto mode
                    if dont_remember_requested and not quit_requested:
                        word_manager.decrease_word_score(word)
                        dont_remember_requested = False
                        
                        # Continue to next word automatically
                        next_word_requested = True

                # Stop any playing audio before moving to next word
                audio_manager.stop_current_audio()
                
                next_word_requested = False
                translation_requested = False
                learned_requested = False
                priority_requested = False
                remember_requested = False
                dont_remember_requested = False
                word_index += 1
                
    except KeyboardInterrupt:
        print("\nStopped by user (Ctrl+C)")
        quit_requested = True
    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        print("\nProgram encountered an error but will try to continue...")
        print("If this keeps happening, please report the error above.")
        input("Press Enter to restart or Ctrl+C to quit...")
        # Try to restart the main loop
        main()


if __name__ == "__main__":
    main()
