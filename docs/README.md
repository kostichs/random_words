# Random Words Project

Simple automatic word pronunciation application.

## Features

- Auto-loads words from input folder
- Random word selection 
- Automatic audio pronunciation with configurable intervals
- Text-to-Speech support for multiple languages

## Project Structure

```
random-words/
├── src/
│   ├── main.py           # Application entry point
│   ├── word_manager.py   # Word loading and statistics
│   ├── audio_manager.py  # Text-to-Speech functionality
│   ├── config.py         # Configuration management
│   └── ui.py            # Console user interface
├── input/               # Word files to be loaded
│   └── german_words.txt # Sample German vocabulary
├── data/                # Auto-created for data storage
│   ├── word_stats.json  # Word statistics
│   ├── config.json      # User settings
│   └── audio_cache/     # Cached audio files
├── docs/
│   └── README.md        # This file
└── requirements.txt     # Python dependencies
```

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python src/main.py
```

## Word File Format

Create text files with words, one per line:

```
hello
world
computer
programming
```

Or with translations (using ` | ` separator):

```
der Hund | собака
die Katze | кошка
das Haus | дом
das Auto | машина
```

## Usage

1. **Add Word Files**: Place .txt files with word lists in the `input/` folder
2. **Run Application**: `python src/main.py`
3. **Choose Mode**: 
   - Manual mode: Press keys to advance words
   - Auto mode: Words play automatically with intervals
4. **Configure**: Set number of words and timing (auto mode only)
5. **Listen**: Words are pronounced according to your settings
6. **Stop**: Press 'q' or Ctrl+C to stop

Application automatically detects language from filename:
- Files containing "german" or "deutsch" → German (de)
- Files containing "spanish" or "espanol" → Spanish (es)  
- Files containing "french" or "francais" → French (fr)
- All other files → English (en)

## Configuration

Edit `data/config.json`:
- `words_per_session`: Number of words to play (default: 10)
- `playback_interval`: Seconds between words (0 = manual mode, default: 0)
- `word_range_min`: Minimum words to select (default: 1)
- `word_range_max`: Maximum words to select (default: 50)

## Control Modes

**Manual Mode** (`playback_interval: 0`):
- Press SPACE for next word
- Press ENTER for translation (if available)
- Press 'q' to quit

**Auto Mode** (`playback_interval: 5`):
- Words play automatically every 5 seconds
- Press SPACE for next word immediately
- Press ENTER for translation (if available)
- Press 'q' to quit

## Translation Features

- Add translations using format: `word | перевод`
- Translations are displayed in console
- Press ENTER to hear translation pronounced in Russian
- Statistics track both word and translation usage

## Audio Requirements

### Text-to-Speech Engines
- **gtts**: Google Text-to-Speech (requires internet)
- **pyttsx3**: Offline text-to-speech

### Audio Playback Libraries
The application requires audio playback libraries that don't steal window focus:

**Primary (Recommended):**
```bash
pip install pygame
```

**Fallback options:**
```bash
pip install playsound
# or
pip install pydub simpleaudio
```

**For VR/Background Use:**
Install pygame to ensure audio plays without opening external players or stealing focus from your VR application.
