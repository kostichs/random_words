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
        self.learned = False         # Mark as learned to exclude from future study
        self.priority = False        # Mark as priority word to always include in sessions
        self.score = 0               # Knowledge score: 0 = unknown, higher = better known
        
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
            "last_used": self.last_used,
            "learned": self.learned,
            "priority": self.priority,
            "score": self.score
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
        word.learned = data.get("learned", False)
        word.priority = data.get("priority", False)
        word.score = data.get("score", 0)
        return word


class WordManager:
    """Manages word collections with persistent storage"""
    
    def __init__(self, config, language: str = "german"):
        self.config = config
        self.language = language
        self.words: List[Word] = []
        self.db_file = Path(f"data/word_database_{language}.json")
        self.db_file.parent.mkdir(exist_ok=True)
        
        # Language settings
        self.language_map = {
            "german": {"code": "de", "folder": "german"},
            "english": {"code": "en", "folder": "english"}, 
            "spanish": {"code": "es", "folder": "spanish"}
        }
        
        # Load existing word database
        self._load_word_database()
        
        # Sync with input folder to add new words
        self._sync_with_input_folder()
    
    def _load_word_database(self):
        """Load existing word database from JSON"""
        print(f"Loading database from: {self.db_file}")
        if self.db_file.exists():
            try:
                with open(self.db_file, 'r', encoding='utf-8') as file:
                    data = json.load(file)
                    self.words = [Word.from_dict(word_data) for word_data in data]
                print(f"Successfully loaded {len(self.words)} words from database")
            except Exception as e:
                print(f"Error loading word database: {e}")
                self.words = []
        else:
            print(f"Database file not found, starting with empty word list")
            self.words = []
    
    def _sync_with_input_folder(self) -> int:
        """Sync new words from language-specific input folder with database"""
        language_info = self.language_map.get(self.language, {"code": "en", "folder": "english"})
        input_folder = Path(f"input/{language_info['folder']}")
        
        print(f"Syncing with input folder: {input_folder}")
        
        if not input_folder.exists():
            print(f"Input folder for {self.language} not found: {input_folder}")
            return 0
        
        existing_words = {word.text.lower(): word for word in self.words}
        new_words_count = 0
        total_words_in_files = 0
        
        # Get all .txt files from language-specific input folder
        txt_files = list(input_folder.glob("*.txt"))
        print(f"Found {len(txt_files)} .txt files in {input_folder}")
        
        for file_path in txt_files:
            print(f"Processing file: {file_path}")
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    lines = file.readlines()
                    print(f"File {file_path.name} has {len(lines)} lines")
                    
                    for line_num, line in enumerate(lines, 1):
                        line = line.strip()
                        total_words_in_files += 1
                        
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
                                # Set language based on selected language
                                language_code = language_info['code']
                                word = Word(text, translation, language_code)
                                
                                # Set first added timestamp
                                word.first_added = datetime.now().isoformat()
                                
                                self.words.append(word)
                                existing_words[text.lower()] = word
                                new_words_count += 1
                                print(f"Added new word: {text}")
                        
            except Exception as e:
                print(f"Error reading {file_path}: {e}")
        
        print(f"Sync complete: Found {total_words_in_files} total lines in files")
        print(f"Existing words in database: {len(existing_words) - new_words_count}")
        print(f"New words added: {new_words_count}")
        
        if new_words_count > 0:
            print(f"Saving {new_words_count} new words to database")
            self._save_word_database()
        else:
            print("No new words to save")
        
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
    
    def get_words_by_selection(self, selection_type: str, param1: int = None, param2: int = None, reverse_translation: bool = False) -> List[Word]:
        """Get words based on selection type and parameters
        
        Args:
            selection_type: 'count', 'all', 'range', 'from_start', 'by_score'
            param1: First parameter (count or start index)
            param2: Second parameter (end index for range)
        
        Returns:
            List of selected words (excluding learned words)
        """
        if not self.words:
            return []
        
        # Get only unlearned words for selection
        unlearned_words = self.get_unlearned_words()
        
        # Store reverse translation flag for priority filtering
        self._current_reverse_translation = reverse_translation
        
        # Filter out words without translation for reverse direction
        if reverse_translation:
            unlearned_words = [word for word in unlearned_words if word.translation and word.translation.strip()]
            if not unlearned_words:
                print("No words with translations available for reverse direction study.")
                return []
        
        if not unlearned_words:
            print("All words are marked as learned. No words available for study.")
            return []
        
        if selection_type == "all":
            # All unlearned words
            for word in unlearned_words:
                word.times_used += 1
            return unlearned_words
            
        elif selection_type == "count":
            # Specific count including priority words
            return self._get_words_with_priority(param1, unlearned_words)
            
        elif selection_type == "range":
            # Range from param1 to param2 (1-based indexing) from unlearned words
            start_idx = max(0, min(param1 - 1, len(unlearned_words) - 1))
            end_idx = max(start_idx + 1, min(param2, len(unlearned_words)))
            
            selected = unlearned_words[start_idx:end_idx]
            # Mark selected words as used
            for word in selected:
                word.times_used += 1
            return selected
            
        elif selection_type == "from_start":
            # From param1 to end (1-based indexing) from unlearned words
            start_idx = max(0, min(param1 - 1, len(unlearned_words) - 1))
            
            selected = unlearned_words[start_idx:]
            # Mark selected words as used
            for word in selected:
                word.times_used += 1
            return selected
            
        elif selection_type == "by_score":
            # Score-based selection - words with lowest scores first
            selected_words = self.get_words_by_score(param1)  # param1 is the count limit
            
            # Filter for reverse translation if needed
            if reverse_translation:
                selected_words = [word for word in selected_words if word.translation and word.translation.strip()]
            
            # Mark selected words as used
            for word in selected_words:
                word.times_used += 1
            
            print(f"Selected {len(selected_words)} words by score (lowest first)")
            return selected_words
        
        else:
            # Default to count of 30 from unlearned words
            return self._get_random_unlearned_words(30, unlearned_words)
    
    def _get_random_unlearned_words(self, count: int, unlearned_words: List[Word]) -> List[Word]:
        """Get random words from unlearned words list"""
        if not unlearned_words:
            return []
        
        # Ensure count is within available range
        selected_count = min(count, len(unlearned_words))
        
        # Select random words with weighted probability
        return self._weighted_random_selection(unlearned_words, selected_count)
    
    def _get_words_with_priority(self, count: int, unlearned_words: List[Word]) -> List[Word]:
        """Get words with priority words always included"""
        if not unlearned_words:
            return []
        
        # Get priority words (unlearned only) 
        priority_words = [word for word in unlearned_words if word.priority]
        non_priority_words = [word for word in unlearned_words if not word.priority]
        
        # Filter priority words for reverse translation if needed
        if hasattr(self, '_current_reverse_translation') and self._current_reverse_translation:
            priority_words = [word for word in priority_words if word.translation and word.translation.strip()]
        
        selected_words = []
        
        # Always include all priority words first
        selected_words.extend(priority_words)
        for word in priority_words:
            word.times_used += 1
        
        # Calculate remaining slots
        remaining_count = max(0, count - len(priority_words))
        
        if remaining_count > 0 and non_priority_words:
            # Fill remaining slots with regular words
            additional_words = self._weighted_random_selection(non_priority_words, 
                                                             min(remaining_count, len(non_priority_words)))
            selected_words.extend(additional_words)
        
        print(f"Selected {len(priority_words)} priority words and {len(selected_words) - len(priority_words)} regular words")
        return selected_words
    
    def mark_word_spoken(self, word: Word):
        """Mark word as spoken and update statistics"""
        try:
            word.times_spoken += 1
            word.last_used = datetime.now().isoformat()
            
            # Save database after each spoken word
            self._save_word_database()
        except Exception as e:
            print(f"Error updating word statistics: {e}")
    
    def mark_translation_spoken(self, word: Word):
        """Mark translation as spoken and update statistics"""
        try:
            word.translation_spoken += 1
            word.last_used = datetime.now().isoformat()
            
            # Save database after each spoken translation
            self._save_word_database()
        except Exception as e:
            print(f"Error updating translation statistics: {e}")
    
    def mark_word_as_learned(self, word: Word):
        """Mark word as learned to exclude from future study"""
        try:
            word.learned = True
            word.last_used = datetime.now().isoformat()
            
            # Save database after marking as learned
            self._save_word_database()
            print(f"Word '{word.text}' marked as learned and will be excluded from future sessions.")
        except Exception as e:
            print(f"Error marking word as learned: {e}")
    
    def unmark_word_as_learned(self, word: Word):
        """Remove learned status from word"""
        try:
            word.learned = False
            
            # Save database after unmarking
            self._save_word_database()
            print(f"Word '{word.text}' unmarked as learned and will be included in future sessions.")
        except Exception as e:
            print(f"Error unmarking word as learned: {e}")
    
    def get_learned_words_count(self) -> int:
        """Get count of learned words"""
        return sum(1 for word in self.words if word.learned)
    
    def get_unlearned_words(self) -> List[Word]:
        """Get all unlearned words"""
        return [word for word in self.words if not word.learned]
    
    def mark_word_as_priority(self, word: Word):
        """Mark word as priority to always include in sessions"""
        try:
            word.priority = True
            word.last_used = datetime.now().isoformat()
            
            # Save database after marking as priority
            self._save_word_database()
            print(f"Word '{word.text}' marked as priority and will be included in every session.")
        except Exception as e:
            print(f"Error marking word as priority: {e}")
    
    def unmark_word_as_priority(self, word: Word):
        """Remove priority status from word"""
        try:
            word.priority = False
            
            # Save database after unmarking
            self._save_word_database()
            print(f"Word '{word.text}' priority removed - back to normal mode.")
        except Exception as e:
            print(f"Error removing word priority: {e}")
    
    def toggle_word_priority(self, word: Word):
        """Toggle priority status of word"""
        if word.priority:
            self.unmark_word_as_priority(word)
        else:
            self.mark_word_as_priority(word)
    
    def get_priority_words(self) -> List[Word]:
        """Get all priority words that are not learned"""
        return [word for word in self.words if word.priority and not word.learned]
    
    def get_priority_words_count(self) -> int:
        """Get count of priority words"""
        return sum(1 for word in self.words if word.priority and not word.learned)
    
    def increase_word_score(self, word: Word):
        """Increase word score (remember/know it)"""
        try:
            word.score += 1
            word.last_used = datetime.now().isoformat()
            
            # Save database after score change
            self._save_word_database()
            print(f"Word '{word.text}' score increased to {word.score}")
        except Exception as e:
            print(f"Error increasing word score: {e}")
    
    def decrease_word_score(self, word: Word):
        """Decrease word score (don't remember/don't know it)"""
        try:
            word.score = max(0, word.score - 1)  # Minimum score is 0
            word.last_used = datetime.now().isoformat()
            
            # Save database after score change
            self._save_word_database()
            print(f"Word '{word.text}' score decreased to {word.score}")
        except Exception as e:
            print(f"Error decreasing word score: {e}")
    
    def get_words_by_score(self, limit: int = None) -> List[Word]:
        """Get words sorted by score (lowest first) for score-based learning"""
        unlearned_words = self.get_unlearned_words()
        # Sort by score (ascending), then by times_used (ascending) for tie-breaking
        sorted_words = sorted(unlearned_words, key=lambda w: (w.score, w.times_used))
        
        if limit:
            return sorted_words[:limit]
        return sorted_words
    
    def get_score_statistics(self) -> Dict:
        """Get statistics about word scores"""
        if not self.words:
            return {"avg_score": 0, "min_score": 0, "max_score": 0, "score_distribution": {}}
        
        scores = [word.score for word in self.words if not word.learned]
        if not scores:
            return {"avg_score": 0, "min_score": 0, "max_score": 0, "score_distribution": {}}
        
        # Score distribution
        score_dist = {}
        for score in scores:
            score_dist[score] = score_dist.get(score, 0) + 1
        
        return {
            "avg_score": sum(scores) / len(scores),
            "min_score": min(scores),
            "max_score": max(scores),
            "score_distribution": score_dist
        }
    
    def get_statistics(self) -> Dict:
        """Get overall statistics"""
        if not self.words:
            return {
                "total_words": 0,
                "learned_words": 0,
                "unlearned_words": 0,
                "most_used": None,
                "least_used": None,
                "total_spoken": 0
            }
        
        learned_count = self.get_learned_words_count()
        unlearned_words = self.get_unlearned_words()
        total_spoken = sum(word.times_spoken for word in self.words)
        
        most_used = None
        least_used = None
        if self.words:
            most_used = max(self.words, key=lambda w: w.times_spoken)
            least_used = min(self.words, key=lambda w: w.times_spoken)
        
        priority_count = self.get_priority_words_count()
        score_stats = self.get_score_statistics()
        
        return {
            "total_words": len(self.words),
            "learned_words": learned_count,
            "unlearned_words": len(unlearned_words),
            "priority_words": priority_count,
            "total_spoken": total_spoken,
            "avg_score": round(score_stats.get("avg_score", 0), 1),
            "most_used": f"{most_used.text} ({most_used.times_spoken})" if most_used else "None",
            "least_used": f"{least_used.text} ({least_used.times_spoken})" if least_used else "None"
        }
    
    def get_language_code(self) -> str:
        """Get language code for TTS"""
        return self.language_map.get(self.language, {"code": "en"})["code"]
    
    def get_available_languages(self) -> List[str]:
        """Get list of available languages"""
        available = []
        input_folder = Path("input")
        
        if not input_folder.exists():
            return available
            
        for lang_name, lang_info in self.language_map.items():
            lang_folder = input_folder / lang_info["folder"]
            if lang_folder.exists() and any(lang_folder.glob("*.txt")):
                available.append(lang_name)
        
        return available
    

