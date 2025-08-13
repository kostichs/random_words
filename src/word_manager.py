"""
Word Manager Module
Handles word loading and selection
"""

import json
import random
from typing import List, Dict
from pathlib import Path
from datetime import datetime


class Word:
    """Represents a single word with statistics"""
    
    def __init__(self, text: str, translation: str = "", language: str = "en"):
        self.text = text.strip()
        self.translation = translation.strip()
        self.language = language
        self.times_used = 0          # How many times selected for random
        self.times_spoken = 0        # How many times actually spoken
        self.translation_spoken = 0  # How many times translation was spoken
        self.first_added = None      # When first added to system
        self.last_used = None        # When last time was spoken
        
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON storage"""
        return {
            "text": self.text,
            "translation": self.translation,
            "language": self.language,
            "times_used": self.times_used,
            "times_spoken": self.times_spoken,
            "translation_spoken": self.translation_spoken,
            "first_added": self.first_added,
            "last_used": self.last_used
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "Word":
        """Create from dictionary"""
        word = cls(data["text"], data.get("translation", ""), data.get("language", "en"))
        word.times_used = data.get("times_used", 0)
        word.times_spoken = data.get("times_spoken", 0)
        word.translation_spoken = data.get("translation_spoken", 0)
        word.first_added = data.get("first_added")
        word.last_used = data.get("last_used")
        return word


class WordManager:
    """Manages word collections with persistent storage"""
    
    def __init__(self, config):
        self.config = config
        self.words: List[Word] = []
        self.db_file = Path("data/word_database.json")
        self.db_file.parent.mkdir(exist_ok=True)
        
        # Load existing word database
        self._load_word_database()
        
        # Sync with input folder to add new words
        self._sync_with_input_folder()
    
    def _load_word_database(self):
        """Load existing word database from JSON"""
        if self.db_file.exists():
            try:
                with open(self.db_file, 'r', encoding='utf-8') as file:
                    data = json.load(file)
                    self.words = [Word.from_dict(word_data) for word_data in data]
                print(f"Loaded {len(self.words)} words from database")
            except Exception as e:
                print(f"Error loading word database: {e}")
                self.words = []
    
    def _sync_with_input_folder(self) -> int:
        """Sync new words from input folder with database"""
        input_folder = Path("input")
        if not input_folder.exists():
            print("Input folder not found")
            return 0
        
        existing_words = {word.text.lower(): word for word in self.words}
        new_words_count = 0
        
        # Get all .txt files from input folder
        for file_path in input_folder.glob("*.txt"):
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    for line in file:
                        line = line.strip()
                        if line and not line.startswith('#'):
                            # Parse word and translation
                            if ' | ' in line:
                                text, translation = line.split(' | ', 1)
                                text = text.strip()
                                translation = translation.strip()
                            else:
                                text = line.strip()
                                translation = ""
                            
                            # Check if word already exists in database
                            if text.lower() not in existing_words:
                                word = Word(text, translation)
                                
                                # Detect language from filename
                                filename = file_path.stem.lower()
                                if 'german' in filename or 'deutsch' in filename:
                                    word.language = 'de'
                                elif 'spanish' in filename or 'espanol' in filename:
                                    word.language = 'es'
                                elif 'french' in filename or 'francais' in filename:
                                    word.language = 'fr'
                                else:
                                    word.language = 'en'
                                
                                # Set first added timestamp
                                word.first_added = datetime.now().isoformat()
                                
                                self.words.append(word)
                                existing_words[text.lower()] = word
                                new_words_count += 1
                        
            except Exception as e:
                print(f"Error reading {file_path}: {e}")
        
        if new_words_count > 0:
            print(f"Added {new_words_count} new words to database")
            self._save_word_database()
        
        return len(self.words)
    
    def _save_word_database(self):
        """Save word database to JSON"""
        try:
            data = [word.to_dict() for word in self.words]
            with open(self.db_file, 'w', encoding='utf-8') as file:
                json.dump(data, file, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error saving word database: {e}")
    
    def get_random_words(self, count: int, filter_type: str = "all") -> List[Word]:
        """Get random words based on filter criteria"""
        if not self.words:
            return []
        
        # Apply word range limits from config
        min_words = self.config.get("word_range_min", 1)
        max_words = self.config.get("word_range_max", len(self.words))
        
        # Ensure count is within allowed range
        count = max(min_words, min(count, max_words, len(self.words)))
        
        # Filter words based on criteria
        filtered_words = self._filter_words(filter_type)
        
        if not filtered_words:
            filtered_words = self.words
        
        # Select random words with weighted probability
        selected_count = min(count, len(filtered_words))
        return self._weighted_random_selection(filtered_words, selected_count)
    
    def _filter_words(self, filter_type: str) -> List[Word]:
        """Filter words based on learning status"""
        return self.words
    
    def _weighted_random_selection(self, words: List[Word], count: int) -> List[Word]:
        """Weighted random selection - words with fewer uses are more likely"""
        if len(words) <= count:
            # Mark all words as used
            for word in words:
                word.times_used += 1
            return words
        
        # Calculate weights (inverse of times_used + 1)
        weights = []
        for word in words:
            weight = 1.0 / (word.times_used + 1)
            weights.append(weight)
        
        # Select with weighted probability
        selected = random.choices(words, weights=weights, k=count)
        
        # Mark selected words as used
        for word in selected:
            word.times_used += 1
        
        return selected
    
    def mark_word_spoken(self, word: Word):
        """Mark word as spoken and update statistics"""
        word.times_spoken += 1
        word.last_used = datetime.now().isoformat()
        
        # Save database after each spoken word
        self._save_word_database()
    
    def mark_translation_spoken(self, word: Word):
        """Mark translation as spoken and update statistics"""
        word.translation_spoken += 1
        word.last_used = datetime.now().isoformat()
        
        # Save database after each spoken translation
        self._save_word_database()
    
    def get_statistics(self) -> Dict:
        """Get overall statistics"""
        if not self.words:
            return {
                "total_words": 0,
                "most_used": None,
                "least_used": None,
                "total_spoken": 0
            }
        
        total_spoken = sum(word.times_spoken for word in self.words)
        most_used = max(self.words, key=lambda w: w.times_spoken)
        least_used = min(self.words, key=lambda w: w.times_spoken)
        
        return {
            "total_words": len(self.words),
            "total_spoken": total_spoken,
            "most_used": f"{most_used.text} ({most_used.times_spoken})",
            "least_used": f"{least_used.text} ({least_used.times_spoken})"
        }
    

