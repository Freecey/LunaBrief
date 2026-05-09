"""
test_mixer.py — Tests pour le mixer audio
"""

import pytest
from pathlib import Path
import struct

from src.mixer import AudioMixer


class TestAudioMixer:
    """Tests pour AudioMixer."""
    
    def setup_method(self):
        """Setup pour chaque test."""
        self.mixer = AudioMixer()
    
    def test_mixer_init(self):
        """Test initialisation du mixer."""
        assert self.mixer.voice_volume > 0
        assert self.mixer.music_volume > 0
        assert self.mixer.output_bitrate == "128k"
    
    def test_create_concat_list(self, tmp_path):
        """Test création de la liste de concaténation."""
        files = [
            tmp_path / "file1.wav",
            tmp_path / "file2.wav",
        ]
        
        list_path = self.mixer._create_concat_list(files)
        
        assert list_path.exists()
        content = list_path.read_text()
        assert "file 'file1.wav'" in content
        assert "file 'file2.wav'" in content
    
    def test_mix_requires_voice_files(self, tmp_path):
        """Test que mix nécessite au moins un fichier voix."""
        output = tmp_path / "output.mp3"
        
        with pytest.raises(ValueError, match="fichier voix"):
            self.mixer.mix([], output)
    
    def test_mix_nonexistent_files(self, tmp_path):
        """Test mix avec fichiers inexistants."""
        output = tmp_path / "output.mp3"
        
        with pytest.raises(ValueError, match="aucun fichier audio valide"):
            self.mixer.mix(
                [tmp_path / "nonexistent.wav"],
                output
            )
    
    def test_get_duration_nonexistent(self, tmp_path):
        """Test get_duration avec fichier inexistant."""
        # Should return 0.0 for nonexistent
        duration = self.mixer.get_duration(tmp_path / "nonexistent.mp3")
        
        assert duration == 0.0


class TestAudioMixerFFmpeg:
    """Tests qui nécessitent ffmpeg (skip si pas disponible)."""
    
    def setup_method(self):
        import shutil
        self.skip_if_no_ffmpeg()
        self.mixer = AudioMixer()
    
    def skip_if_no_ffmpeg(self):
        """Skip le test si ffmpeg pas disponible."""
        import shutil
        if not shutil.which("ffmpeg"):
            pytest.skip("ffmpeg not available")
    
    def test_mix_single_wav_file(self, tmp_path):
        """Test mix avec un seul fichier WAV."""
        # Create a minimal valid WAV file
        wav_file = tmp_path / "test.wav"
        self._create_minimal_wav(wav_file)
        
        output = tmp_path / "output.mp3"
        
        result = self.mixer.mix([wav_file], output)
        
        assert result.exists()
        assert result.suffix == ".mp3"
    
    def _create_minimal_wav(self, path: Path):
        """Crée un fichier WAV minimal valide."""
        sample_rate = 44100
        num_channels = 1
        bits_per_sample = 16
        num_samples = sample_rate  # 1 seconde
        
        data_size = num_samples * num_channels * (bits_per_sample // 8)
        
        with open(path, 'wb') as f:
            f.write(b'RIFF')
            f.write(struct.pack('<I', 36 + data_size))
            f.write(b'WAVE')
            f.write(b'fmt ')
            f.write(struct.pack('<I', 16))
            f.write(struct.pack('<H', 1))
            f.write(struct.pack('<H', num_channels))
            f.write(struct.pack('<I', sample_rate))
            f.write(struct.pack('<I', sample_rate * num_channels * bits_per_sample // 8))
            f.write(struct.pack('<H', num_channels * bits_per_sample // 8))
            f.write(struct.pack('<H', bits_per_sample))
            f.write(b'data')
            f.write(struct.pack('<I', data_size))
            f.write(b'\x00' * data_size)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])