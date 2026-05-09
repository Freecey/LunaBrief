"""
music_source.py — Background music pour LunaBrief

Sélectionne de la musique de fond CC0 pour le briefing.
Version MVP: fichiers pré-sélectionnés dans resources/music/

par Luna pour Luna 🎵
"""

import random
from pathlib import Path
from typing import Optional, List

from .config import get_config


class MusicSource:
    """
    Source de musique de fond pour LunaBrief.
    
    Version MVP: sélectionne parmi des fichiers CC0 pré-installés.
    Phase 2: pourrait intégrer Pixabay ou MiniMax pour générer de la musique.
    """
    
    def __init__(self):
        self.config = get_config()
        self.music_dir = self.config.resources_dir / "music"
    
    def get_random_background(self) -> Optional[Path]:
        """
        Retourne un fichier musique aléatoire.
        
        Returns:
            Path vers le fichier MP3 ou None si aucun disponible
        """
        if not self.music_dir.exists():
            return None
        
        # Find all mp3 files
        music_files = list(self.music_dir.glob("*.mp3"))
        
        if not music_files:
            # Also check for .wav
            music_files = list(self.music_dir.glob("*.wav"))
        
        if not music_files:
            return None
        
        # Random selection
        return random.choice(music_files)
    
    def list_available(self) -> List[Path]:
        """Liste tous les fichiers musique disponibles."""
        if not self.music_dir.exists():
            return []
        
        mp3_files = list(self.music_dir.glob("*.mp3"))
        wav_files = list(self.music_dir.glob("*.wav"))
        
        return mp3_files + wav_files


# === Placeholder music generation ===

def create_placeholder_music():
    """
    Crée un fichier musique placeholder CC0.
    En usage réel, utiliser des fichiers CC0 véritables.
    """
    # This would be replaced with actual CC0 music files
    # For now, just ensure the directory exists
    music_dir = Path("./resources/music")
    music_dir.mkdir(parents=True, exist_ok=True)
    
    # Create a minimal silent MP3 placeholder
    # In production, this would be replaced with real CC0 music
    placeholder = music_dir / "README.md"
    placeholder.write_text("""# Music Background Files

Place your CC0 background music files here (.mp3 or .wav).

Recommended sources for CC0 music:
- https://pixabay.com/music/
- https://freemusicarchive.org/
- https://incompetech.com/

Files should be:
- Ambient/calm style (not distracting)
- 30 seconds minimum
- MP3 or WAV format

Volume recommendation: 0.2-0.3 (background, not distracting)
""")