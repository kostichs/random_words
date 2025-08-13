"""
Configuration Module
Application settings and configuration management
"""

import json
from pathlib import Path
from typing import Dict, Any


class Config:
    """Application configuration manager"""
    
    def __init__(self, config_file: str = "data/config.json"):
        self.config_file = Path(config_file)
        self.config_file.parent.mkdir(exist_ok=True)
        
        # Default configuration
        self.defaults = {
            "words_per_session": 10,
            "playback_interval": 5,  # seconds between words (0 = manual mode)
            "word_range_min": 1,     # minimum words to select
            "word_range_max": 50,    # maximum words to select  
            "cache_audio": True
        }
        
        self.settings = self.defaults.copy()
        self.load_config()
    
    def load_config(self):
        """Load configuration from file"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as file:
                    user_config = json.load(file)
                    self.settings.update(user_config)
            except Exception as e:
                print(f"Error loading config: {e}")
    
    def save_config(self):
        """Save current configuration to file"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as file:
                json.dump(self.settings, file, indent=2)
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        return self.settings.get(key, default)
    
    def set(self, key: str, value: Any):
        """Set configuration value"""
        self.settings[key] = value
        self.save_config()
    
    def reset_to_defaults(self):
        """Reset configuration to default values"""
        self.settings = self.defaults.copy()
        self.save_config()
    
    def get_all_settings(self) -> Dict[str, Any]:
        """Get all current settings"""
        return self.settings.copy()
    
    def update_settings(self, new_settings: Dict[str, Any]):
        """Update multiple settings at once"""
        self.settings.update(new_settings)
        self.save_config()
