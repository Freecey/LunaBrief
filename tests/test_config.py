"""
test_config.py — Tests pour le module config
"""

import os
import pytest
from pathlib import Path
from dotenv import load_dotenv

from src.config import (
    Config,
    load_config,
    get_config,
    reset_config,
    validate_config,
)


class TestConfig:
    """Tests pour la configuration LunaBrief."""
    
    def setup_method(self):
        """Reset config avant chaque test."""
        reset_config()
        # Create temp .env for tests
        self.env_file = Path("./test.env")
        self.env_file.write_text("""
LUNABRIEF_MOCK=true
SPOTIPY_CLIENT_ID=test_id
SPOTIPY_CLIENT_SECRET=test_secret
MINIMAX_API_KEY=test_key
""")
    
    def teardown_method(self):
        """Cleanup after test."""
        if self.env_file.exists():
            self.env_file.unlink()
        reset_config()
    
    def test_load_config(self):
        """Test que la config se charge correctement."""
        load_dotenv(self.env_file)
        config = load_config()
        
        assert config.mock_mode is True
        assert config.spotify_client_id == "test_id"
        assert config.spotify_client_secret == "test_secret"
        assert config.minimax_api_key == "test_key"
    
    def test_get_config_lazy_load(self):
        """Test que get_config fait du lazy loading."""
        load_dotenv(self.env_file)
        
        config1 = get_config()
        config2 = get_config()
        
        assert config1 is config2  # Same instance
    
    def test_validate_config_ffmpeg_missing(self, tmp_path):
        """Test validation quand ffmpeg est manquant."""
        load_dotenv(self.env_file)
        config = load_config()
        config.ffmpeg_path = str(tmp_path / "nonexistent" / "ffmpeg")
        
        errors = validate_config(config)
        
        assert any("FFmpeg non trouvé" in e for e in errors)
    
    def test_validate_config_no_spotify(self, tmp_path, monkeypatch):
        """Test validation sans credentials Spotify."""
        load_dotenv(self.env_file)
        
        # Mock shutil.which pour retourner None (ffmpeg pas trouvé)
        monkeypatch.setattr("shutil.which", lambda x: "/usr/bin/ffmpeg")
        
        config = load_config()
        config.spotify_client_id = None
        config.spotify_client_secret = None
        
        errors = validate_config(config)
        
        assert any("Spotify" in e for e in errors)
    
    def test_config_defaults(self):
        """Test les valeurs par défaut de la config."""
        load_dotenv(self.env_file)
        config = load_config()
        
        assert config.voice_volume == 0.85
        assert config.music_volume == 0.25
        assert config.output_bitrate == "128k"
        assert config.cache_ttl_hours == 6
        assert config.voice_id == "female_french_001"
    
    def test_config_paths(self):
        """Test que les paths sont des Path objects."""
        load_dotenv(self.env_file)
        config = load_config()
        
        assert isinstance(config.output_dir, Path)
        assert isinstance(config.cache_dir, Path)
        assert isinstance(config.briefings_dir, Path)
        assert isinstance(config.resources_dir, Path)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])