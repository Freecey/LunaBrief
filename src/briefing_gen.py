"""
briefing_gen.py — Générateur de script pour LunaBrief

Génère un briefing musical structuré à partir des données Spotify.
Format: français oral, sections courtes, durée 3-5 minutes.

par Luna pour Luna 🎵
"""

import re
from typing import Dict, List, Any
from datetime import date

from .config import get_config


class BriefingGenerator:
    """
    Génère un script de briefing musical.
    
    Structure du briefing:
    - Introduction (问候 + date)
    - Titres Chauds (Top 5 du jour)
    - Artists à Surveiller (émergents)
    - En Résumé
    """
    
    def __init__(self):
        self.config = get_config()
    
    def generate(self, tracks: List[Any], max_duration_min: int = 5) -> Dict[str, Any]:
        """
        Génère le briefing complet.
        
        Args:
            tracks: Liste de Track du Top 50
            max_duration_min: Durée maximale en minutes
        
        Returns:
            Dict avec 'text', 'sections', 'estimated_duration'
        """
        if not tracks:
            return self._generate_empty_briefing()
        
        # Intro
        intro = self._generate_intro()
        
        # Hot tracks (top 10)
        hot_tracks = self._generate_hot_tracks(tracks[:10])
        
        # Emerging artists (tracks 11-30, on garde les meilleurs)
        emerging = self._generate_emerging(tracks[10:30])
        
        # Outro
        outro = self._generate_outro()
        
        # Combine all text
        full_text = f"{intro}\n\n{hot_tracks}\n\n{emerging}\n\n{outro}"
        
        # Estimate duration
        word_count = len(full_text.split())
        estimated_duration = word_count / 140  # ~140 words/min
        
        return {
            "text": full_text,
            "sections": {
                "intro": intro,
                "hot_tracks": hot_tracks,
                "emerging": emerging,
                "outro": outro,
            },
            "word_count": word_count,
            "estimated_duration": round(estimated_duration, 1),
            "tracks_count": len(tracks),
        }
    
    def _generate_empty_briefing(self) -> Dict[str, Any]:
        """Génère un briefing vide (pas de données)."""
        today = date.today().strftime("%d %B %Y")
        text = f"""Bonjour et bienvenue dans ton briefing musical du {today}.

Aujourd'hui je n'ai pas pu récupérer les charts Spotify. 
Vérifie ta connexion ou tes identifiants Spotify.

Reviens demain pour un vrai briefing musical !
"""
        return {
            "text": text,
            "sections": {},
            "word_count": len(text.split()),
            "estimated_duration": 1.0,
            "tracks_count": 0,
        }
    
    def _generate_intro(self) -> str:
        """Génère l'introduction du briefing."""
        today = date.today().strftime("%d %B %Y")
        
        intro = f"""Bonjour et bienvenue dans ton briefing musical !

On est le {today}, et voici ce qui se passe dans le monde de la musique aujourd'hui.

Prépare-toi, on part direct dans le vif du sujet !"""
        
        return intro
    
    def _generate_hot_tracks(self, tracks: List[Any]) -> str:
        """Génère la section Titres Chauds."""
        if not tracks:
            return "Pas de titres chauds aujourd'hui."
        
        lines = ["🔥 TITRES CHAUDS DU MOMENT\n"]
        
        for i, track in enumerate(tracks[:5], 1):
            # Clean title for oral
            title = self._clean_for_oral(track.title)
            artist = self._clean_for_oral(track.artist)
            
            # Add a comment based on features if available
            comment = self._get_track_comment(track)
            
            lines.append(f"{i}. {title} — {artist}")
            if comment:
                lines.append(f"   💡 {comment}")
            lines.append("")
        
        return "\n".join(lines)
    
    def _generate_emerging(self, tracks: List[Any]) -> str:
        """Génère la section Artists à Surveiller."""
        if not tracks:
            return ""
        
        # Filter tracks with good energy but not too popular
        emerging = [t for t in tracks if t.popularity < 80][:5]
        
        if not emerging:
            return ""
        
        lines = ["🌟 ARTISTES À SURVEILLER\n"]
        
        for i, track in enumerate(emerging, 1):
            title = self._clean_for_oral(track.title)
            artist = self._clean_for_oral(track.artist)
            
            lines.append(f"{i}. {artist} avec \"{title}\"")
            lines.append("")
        
        return "\n".join(lines)
    
    def _generate_outro(self) -> str:
        """Génère la conclusion du briefing."""
        outro = """C'était le briefing musical du jour !

N'oublie pas de suivre les playlists LunaBrief sur Spotify
pour rester à jour sur les tendances.

On se retrouve demain pour un nouveau briefing !"""
        
        return outro
    
    def _clean_for_oral(self, text: str) -> str:
        """Nettoie le texte pour une lecture orale fluide."""
        if not text:
            return ""
        
        # Remove parenthetical content (remixes, versions, etc.)
        text = re.sub(r'\([^)]*\)', '', text)
        
        # Remove brackets content
        text = re.sub(r'\[[^]]*\]', '', text)
        
        # Remove featuring info (will mention in text)
        text = re.sub(r'\s*[\(\[]*\s*feat\.?\s*.*', '', text, flags=re.IGNORECASE)
        
        # Clean up multiple spaces
        text = re.sub(r'\s+', ' ', text)
        
        # Clean up trailing punctuation
        text = text.strip().rstrip('.,;:')
        
        return text if text else "( Titre inconnu )"
    
    def _get_track_comment(self, track: Any) -> str:
        """Génère un commentaire sur le track basé sur ses features."""
        features = track.features or {}
        
        if not features:
            return ""
        
        energy = features.get("energy", 0.5)
        valence = features.get("valence", 0.5)  # 0 = sad, 1 = happy
        
        if energy > 0.8 and valence > 0.6:
            return "Un titre très énergique qui donne la patate !"
        elif energy > 0.7:
            return "Du lourd, du puissant !"
        elif valence > 0.7:
            return "Un truc vraiment positif et punchy !"
        elif valence < 0.4:
            return "Plus calme, pour l'ambiance"
        elif features.get("tempo", 120) > 140:
            return "节奏快的, pour dancer !"
        else:
            return ""


# === Helpers ===

def estimate_duration(text: str, words_per_min: int = 140) -> float:
    """Estime la durée de lecture d'un texte."""
    word_count = len(text.split())
    return word_count / words_per_min


def save_briefing(briefing: Dict, output_path: str) -> str:
    """Sauvegarde le briefing en fichier texte."""
    text = briefing.get("text", "")
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(text)
    
    return output_path