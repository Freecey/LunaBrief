"""
mixer.py — Mix audio avec FFmpeg pour LunaBrief

Prend les fichiers voix + musique et les mix en un briefing final.
Utilise subprocess pour appeler ffmpeg.

par Luna pour Luna 🎵
"""

import subprocess
import shutil
from pathlib import Path
from typing import Optional, List

from .config import get_config


class AudioMixer:
    """
    Mixer audio pour combiner voix et musique de fond.
    
    Utilise ffmpeg en subprocess pour le mixage.
    """
    
    def __init__(self, ffmpeg_path: Optional[str] = None):
        self.config = get_config()
        self.ffmpeg_path = ffmpeg_path or self.config.ffmpeg_path
        self.voice_volume = self.config.voice_volume
        self.music_volume = self.config.music_volume
        self.output_bitrate = self.config.output_bitrate
        self.output_sample_rate = self.config.output_sample_rate
    
    def _run_ffmpeg(self, args: List[str]) -> subprocess.CompletedProcess:
        """Exécute ffmpeg et retourne le résultat."""
        try:
            result = subprocess.run(
                [self.ffmpeg_path] + args,
                capture_output=True,
                text=True,
                check=True
            )
            return result
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"FFmpeg error: {e.stderr}")
        except FileNotFoundError:
            raise FileNotFoundError(
                f"FFmpeg non trouvé à '{self.ffmpeg_path}'. "
                "Installe ffmpeg ou vérifie le chemin dans la config."
            )
    
    def mix(
        self,
        voice_files: List[Path],
        output_path: Path,
        music_file: Optional[Path] = None,
        voice_volume: Optional[float] = None,
        music_volume: Optional[float] = None,
    ) -> Path:
        """
        Mix les fichiers audio en un seul briefing.
        
        Args:
            voice_files: Liste des fichiers voix (dans l'ordre)
            output_path: Fichier de sortie MP3
            music_file: Fichier musique de fond (optionnel)
            voice_volume: Volume de la voix (0.0-1.0)
            music_volume: Volume de la musique (0.0-1.0)
        
        Returns:
            Path vers le fichier mixé
        """
        if not voice_files:
            raise ValueError("Au moins un fichier voix est requis")
        
        # Crée le dossier de sortie
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Volume overrides
        vv = voice_volume if voice_volume is not None else self.voice_volume
        mv = music_volume if music_volume is not None else self.music_volume
        
        # === Étape 1 : Concaténer tous les fichiers voix ===
        all_voice_files = [f for f in voice_files if f.exists()]
        
        if not all_voice_files:
            raise ValueError("Aucun fichier audio valide trouvé")
        
        # Single file or multiple?
        if len(all_voice_files) == 1:
            concatenated_voice = all_voice_files[0]
        else:
            concatenated_voice = output_path.parent / "temp_concat.wav"
            concat_list = self._create_concat_list(all_voice_files)
            
            self._run_ffmpeg([
                "-f", "concat",
                "-safe", "0",
                "-i", str(concat_list),
                "-c", "copy",
                str(concatenated_voice)
            ])
            
            concat_list.unlink(missing_ok=True)
        
        try:
            # === Étape 2 : Appliquer le volume et convert ===
            adjusted_voice = output_path.parent / "temp_voice_adj.wav"
            
            self._run_ffmpeg([
                "-i", str(concatenated_voice),
                "-af", f"volume={vv}",
                "-ar", str(self.output_sample_rate),
                str(adjusted_voice)
            ])
            
            # === Étape 3 : Mix voix + musique ===
            if music_file and Path(music_file).exists():
                adjusted_music = output_path.parent / "temp_music_adj.mp3"
                
                # Convert music to same format
                self._run_ffmpeg([
                    "-i", str(music_file),
                    "-af", f"volume={mv}",
                    "-ar", str(self.output_sample_rate),
                    str(adjusted_music)
                ])
                
                # Mix les deux
                self._run_ffmpeg([
                    "-i", str(adjusted_voice),
                    "-i", str(adjusted_music),
                    "-filter_complex",
                    "[0:a][1:a]amix=inputs=2:duration=longest:dropout_transition=2",
                    "-b:a", self.output_bitrate,
                    str(output_path)
                ])
                
                adjusted_music.unlink(missing_ok=True)
            else:
                # Pas de musique
                self._run_ffmpeg([
                    "-i", str(adjusted_voice),
                    "-b:a", self.output_bitrate,
                    str(output_path)
                ])
            
            adjusted_voice.unlink(missing_ok=True)
            
        finally:
            # Cleanup temp files
            if concatenated_voice != all_voice_files[0]:
                concatenated_voice.unlink(missing_ok=True)
        
        return output_path
    
    def _create_concat_list(self, files: List[Path]) -> Path:
        """Crée un fichier de concaténation pour ffmpeg."""
        list_path = files[0].parent / "concat_list.txt"
        with open(list_path, 'w', encoding='utf-8') as f:
            for file_path in files:
                f.write(f"file '{file_path}'\n")
        return list_path
    
    def normalize(self, input_path: Path, output_path: Path) -> Path:
        """Normalise un fichier audio (loudness target -16 LUFS)."""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        self._run_ffmpeg([
            "-i", str(input_path),
            "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
            "-b:a", self.output_bitrate,
            str(output_path)
        ])
        
        return output_path
    
    def get_duration(self, file_path: Path) -> float:
        """Retourne la durée d'un fichier audio en secondes."""
        try:
            result = self._run_ffmpeg([
                "-i", str(file_path),
                "-f", "null",
                "-"
            ])
        except RuntimeError:
            # FFmpeg can't open file (doesn't exist, corrupted, etc.)
            return 0.0
        
        import re
        match = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", result.stderr)
        if match:
            h, m, s = match.groups()
            return int(h) * 3600 + int(m) * 60 + float(s)
        
        return 0.0


# === Helpers synchrones ===

def mix_audio_sync(
    voice_files: List[Path],
    output_path: Optional[Path] = None,
    music_file: Optional[Path] = None,
    voice_volume: float = 0.85,
    music_volume: float = 0.25,
) -> Path:
    """Version synchrone pour les tests."""
    mixer = AudioMixer()
    
    if output_path is None:
        output_path = get_config().output_dir / "briefing.mp3"
    
    return mixer.mix(
        voice_files=voice_files,
        music_file=music_file,
        output_path=output_path,
        voice_volume=voice_volume,
        music_volume=music_volume
    )