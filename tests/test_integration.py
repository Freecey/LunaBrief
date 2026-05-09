"""
test_integration.py — Tests d'intégration pour LunaBrief
"""

import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch

from src.spotify_source import Track, SpotifySource
from src.briefing_gen import BriefingGenerator
from src.music_source import MusicSource


class TestIntegration:
    """Tests d'intégration pour le pipeline LunaBrief."""
    
    def test_full_pipeline_mock(self):
        """Test le pipeline complet en mode mock."""
        # 1. Mock tracks
        mock_tracks = [
            Track(
                id=f"mock_{i}",
                title=f"Titre {i+1}",
                artist=f"Artiste {i+1}",
                album=f"Album {i+1}",
                duration_sec=180 + i * 10,
                cover_url=None,
                popularity=100 - i,
                features={"danceability": 0.7, "energy": 0.8, "valence": 0.6}
            )
            for i in range(50)
        ]
        
        # 2. Generate briefing
        generator = BriefingGenerator()
        briefing = generator.generate(mock_tracks)
        
        assert "text" in briefing
        assert len(briefing["text"]) > 100
        assert briefing["tracks_count"] == 50
        
        # 3. Check music source
        music_source = MusicSource()
        # Should return None or a path (depending on if music files exist)
        music = music_source.get_random_background()
        
        # Just verify it doesn't crash
        assert music is None or isinstance(music, Path)
    
    def test_briefing_with_top_5_features(self):
        """Test que les features sont utilisées dans le briefing."""
        tracks = [
            Track(
                id="high_energy",
                title="High Energy Track",
                artist="Artist",
                album="Album",
                duration_sec=200,
                cover_url=None,
                popularity=90,
                features={"energy": 0.95, "valence": 0.8}
            ),
            Track(
                id="calm_track",
                title="Calm Track",
                artist="Artist",
                album="Album",
                duration_sec=200,
                cover_url=None,
                popularity=70,
                features={"energy": 0.3, "valence": 0.2}
            ),
        ]
        
        generator = BriefingGenerator()
        briefing = generator.generate(tracks)
        
        # Should contain some comment about energy
        assert "énergique" in briefing["text"] or "High Energy Track" in briefing["text"]
    
    def test_empty_briefing_handling(self):
        """Test la gestion d'un briefing vide."""
        generator = BriefingGenerator()
        briefing = generator.generate([])
        
        assert "text" in briefing
        assert "Spotify" in briefing["text"]  # Should mention Spotify issue
        assert briefing["tracks_count"] == 0


class TestSpotifySourceMock:
    """Tests pour SpotifySource avec mock."""
    
    def test_mock_top_50(self):
        """Test get_mock_top_50."""
        from src.spotify_source import get_mock_top_50
        
        tracks = get_mock_top_50()
        
        assert len(tracks) == 50
        assert all(isinstance(t, Track) for t in tracks)
    
    def test_track_to_dict(self):
        """Test conversion Track vers dict."""
        track = Track(
            id="test_123",
            title="Test Track",
            artist="Test Artist",
            album="Test Album",
            duration_sec=200,
            cover_url="https://example.com/cover.jpg",
            popularity=85,
            features={"danceability": 0.7}
        )
        
        d = track.to_dict()
        
        assert d["id"] == "test_123"
        assert d["title"] == "Test Track"
        assert d["features"]["danceability"] == 0.7


class TestMusicSource:
    """Tests pour MusicSource."""
    
    def test_list_available_empty(self):
        """Test list_available quand pas de fichiers."""
        music_source = MusicSource()
        
        # Should return empty list if no files
        files = music_source.list_available()
        
        assert isinstance(files, list)
    
    def test_get_random_no_music(self):
        """Test get_random_background quand pas de musique."""
        music_source = MusicSource()
        
        # Should return None if no music files
        music = music_source.get_random_background()
        
        # Could be None or a path depending on what's in resources/music
        assert music is None or isinstance(music, Path)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])