"""
test_briefing_gen.py — Tests pour le générateur de briefing
"""

import pytest
from src.briefing_gen import BriefingGenerator, estimate_duration, save_briefing
from src.spotify_source import Track


class TestBriefingGenerator:
    """Tests pour BriefingGenerator."""
    
    def setup_method(self):
        """Setup pour chaque test."""
        self.generator = BriefingGenerator()
    
    def test_generate_with_empty_tracks(self):
        """Test generation avec tracks vides."""
        result = self.generator.generate([])
        
        assert "text" in result
        assert result["tracks_count"] == 0
        assert result["estimated_duration"] == 1.0
    
    def test_generate_with_tracks(self):
        """Test generation avec des tracks."""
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
        
        result = self.generator.generate(mock_tracks)
        
        assert "text" in result
        assert "sections" in result
        assert "intro" in result["sections"]
        assert "hot_tracks" in result["sections"]
        assert result["tracks_count"] == 50
        assert result["estimated_duration"] > 0
    
    def test_intro_format(self):
        """Test que l'intro contient la date."""
        intro = self.generator._generate_intro()
        
        assert "Bonjour" in intro
        assert "briefing musical" in intro
    
    def test_hot_tracks_top_5(self):
        """Test que hot_tracks contient bien 5 titres."""
        mock_tracks = [
            Track(
                id=f"mock_{i}",
                title=f"Titre {i+1}",
                artist=f"Artiste {i+1}",
                album=f"Album {i+1}",
                duration_sec=180,
                cover_url=None,
                popularity=100 - i,
                features={}
            )
            for i in range(10)
        ]
        
        hot = self.generator._generate_hot_tracks(mock_tracks)
        
        # Vérifie qu'on a les numéros 1-5
        for i in range(1, 6):
            assert f"{i}." in hot
    
    def test_clean_for_oral_removes_parentheses(self):
        """Test nettoyage des parenthèses."""
        text = self.generator._clean_for_oral("Titre (Remix Version)")
        
        assert "(" not in text
        assert "Remix" not in text
    
    def test_clean_for_oral_removes_brackets(self):
        """Test nettoyage des brackets."""
        text = self.generator._clean_for_oral("Titre [Radio Edit]")
        
        assert "[" not in text
        assert "Radio" not in text
    
    def test_estimate_duration(self):
        """Test estimation de durée."""
        text = "Bonjour et bienvenue dans votre briefing musical aujourd'hui"
        
        duration = estimate_duration(text)
        
        assert duration > 0
        assert duration < 1  # Should be less than 1 minute
    
    def test_save_briefing(self, tmp_path):
        """Test sauvegarde du briefing."""
        briefing = {
            "text": "Test briefing content",
            "sections": {},
            "word_count": 3,
            "estimated_duration": 1.0,
            "tracks_count": 0
        }
        
        output_path = tmp_path / "test_briefing.txt"
        result = save_briefing(briefing, str(output_path))
        
        assert output_path.exists()
        assert output_path.read_text() == "Test briefing content"


class TestTrackComment:
    """Tests pour les commentaires de tracks."""
    
    def setup_method(self):
        self.generator = BriefingGenerator()
    
    def test_high_energy_positive_valence(self):
        """Track énergique et positif."""
        track = Track(
            id="test",
            title="Test",
            artist="Artist",
            album="Album",
            duration_sec=180,
            cover_url=None,
            popularity=80,
            features={"energy": 0.9, "valence": 0.8}
        )
        
        comment = self.generator._get_track_comment(track)
        
        assert "énergique" in comment or "patate" in comment
    
    def test_low_valence_calm(self):
        """Track calme, basse valence."""
        track = Track(
            id="test",
            title="Test",
            artist="Artist",
            album="Album",
            duration_sec=180,
            cover_url=None,
            popularity=80,
            features={"energy": 0.5, "valence": 0.3}
        )
        
        comment = self.generator._get_track_comment(track)
        
        assert "calme" in comment or "ambiance" in comment


if __name__ == "__main__":
    pytest.main([__file__, "-v"])