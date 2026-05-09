"""
config.py — Configuration LunaBrief

Charge le .env, validates les API keys, et fournit les paramètres globaux.
"""

import os
import shutil
from pathlib import Path
from dotenv import load_dotenv
from dataclasses import dataclass
from typing import Optional


@dataclass
class Config:
    """Configuration globale LunaBrief."""
    
    # API Keys
    minimax_api_key: Optional[str] = None
    
    # Spotify
    spotify_client_id: Optional[str] = None
    spotify_client_secret: Optional[str] = None
    
    # Paths
    ffmpeg_path: str = "ffmpeg"
    output_dir: Path = Path("./output")
    cache_dir: Path = Path("./cache")
    briefings_dir: Path = Path("./briefings")
    resources_dir: Path = Path("./resources")
    
    # TTS Settings
    tts_model: str = "speech-01"
    voice_id: str = "female_french_001"  # Voix féminine FR
    tts_speed: float = 1.0  # ~140 words/min
    
    # Music Settings
    music_volume: float = 0.25  # Subtle background music
    
    # Mixer Settings
    voice_volume: float = 0.85
    output_bitrate: str = "128k"
    output_sample_rate: int = 44100
    
    # Cache Settings
    cache_ttl_hours: int = 6
    
    # Debug
    mock_mode: bool = False


def _find_ffmpeg() -> str:
    """Trouve le chemin vers ffmpeg."""
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    
    common_paths = [
        "/usr/bin/ffmpeg",
        "/usr/local/bin/ffmpeg",
        "/opt/homebrew/bin/ffmpeg",
    ]
    
    for path in common_paths:
        if Path(path).exists():
            return path
    
    return "ffmpeg"


def load_config() -> Config:
    """Charge la configuration depuis le .env et l'environnement."""
    load_dotenv()
    
    config = Config()
    
    # API Keys
    config.minimax_api_key = os.getenv("MINIMAX_API_KEY")
    
    # Spotify
    config.spotify_client_id = os.getenv("SPOTIPY_CLIENT_ID")
    config.spotify_client_secret = os.getenv("SPOTIPY_CLIENT_SECRET")
    
    # Paths
    config.ffmpeg_path = os.getenv("FFMPEG_PATH", _find_ffmpeg())
    
    output_dir = os.getenv("LUNABRIEF_OUTPUT_DIR", "./output")
    config.output_dir = Path(output_dir)
    
    cache_dir = os.getenv("LUNABRIEF_CACHE_DIR", "./cache")
    config.cache_dir = Path(cache_dir)
    
    briefings_dir = os.getenv("LUNABRIEF_BRIEFINGS_DIR", "./briefings")
    config.briefings_dir = Path(briefings_dir)
    
    resources_dir = os.getenv("LUNABRIEF_RESOURCES_DIR", "./resources")
    config.resources_dir = Path(resources_dir)
    
    # Settings
    config.mock_mode = os.getenv("LUNABRIEF_MOCK", "false").lower() == "true"
    
    return config


def validate_config(config: Config) -> list[str]:
    """Valide la configuration. Retourne une liste d'erreurs (vide si tout OK)."""
    errors = []
    
    # Vérifie que ffmpeg est disponible
    if shutil.which(config.ffmpeg_path) is None:
        errors.append(f"FFmpeg non trouvé à '{config.ffmpeg_path}'. Installe ffmpeg ou vérifie le chemin.")
    
    # Vérifie les credentials Spotify
    if not config.spotify_client_id or not config.spotify_client_secret:
        errors.append("SPOTIPY_CLIENT_ID/SPOTIPY_CLIENT_SECRET non configurés — scraping Spotify désactivé")
    
    return errors


# Instance globale
_config: Optional[Config] = None


def get_config() -> Config:
    """Retourne la config globale (lazy load)."""
    global _config
    if _config is None:
        _config = load_config()
    return _config


def reset_config():
    """Reset la config (utile pour les tests)."""
    global _config
    _config = None