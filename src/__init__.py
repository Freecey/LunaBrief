"""
LunaBrief — Briefing Musical Quotidien

par Luna pour Luna 🎵
"""

__version__ = "0.1.0"

from .config import get_config, load_config, validate_config, Config
from .briefing_gen import BriefingGenerator
from .spotify_source import SpotifySource, Track
from .tts import TTSEngine, VoiceSegment
from .mixer import AudioMixer
from .music_source import MusicSource

__all__ = [
    "get_config",
    "load_config", 
    "validate_config",
    "Config",
    "BriefingGenerator",
    "SpotifySource",
    "Track",
    "TTSEngine",
    "VoiceSegment",
    "AudioMixer",
    "MusicSource",
]