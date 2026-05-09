"""
spotify_source.py — Spotify API connector pour LunaBrief

Récupère les charts Spotify pour le briefing musical.
Inclut cache local avec TTL 6h.

par Luna pour Luna 🎵
"""

import os
import json
import time
from pathlib import Path
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from dataclasses import dataclass

try:
    import spotipy
    from spotipy.oauth2 import SpotifyClientCredentials
    from spotipy.exceptions import SpotifyException
    SPOTIPY_AVAILABLE = True
except ImportError:
    SPOTIPY_AVAILABLE = False

from .config import get_config


# Spotify Top 50 France playlist ID
TOP_50_FRANCE_ID = "6Oqc9fNNXK2FGHpUeNnPFh"  # Official French Top 50


@dataclass
class Track:
    """Un titre musical."""
    id: str
    title: str
    artist: str
    album: str
    duration_sec: int
    cover_url: Optional[str]
    popularity: int
    features: Dict[str, Any]
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "artist": self.artist,
            "album": self.album,
            "duration_sec": self.duration_sec,
            "cover_url": self.cover_url,
            "popularity": self.popularity,
            "features": self.features,
        }


class SpotifySource:
    """
    Source de données Spotify pour LunaBrief.
    
    Utilise le cache local pour éviter les appels API fréquents.
    TTL par défaut: 6 heures.
    """
    
    def __init__(
        self,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        cache_ttl_hours: int = 6
    ):
        self.config = get_config()
        
        self.client_id = client_id or self.config.spotify_client_id
        self.client_secret = client_secret or self.config.spotify_client_secret
        self.cache_ttl_hours = cache_ttl_hours or self.config.cache_ttl_hours
        
        self._client = None
        self._cache_dir = self.config.cache_dir
        self._cache_dir.mkdir(parents=True, exist_ok=True)
        
        if not SPOTIPY_AVAILABLE:
            raise ImportError("spotipy requis: pip install spotipy")
    
    @property
    def client(self):
        """Lazy initialization du client Spotify."""
        if self._client is None:
            if not self.client_id or not self.client_secret:
                raise ValueError(
                    "SPOTIPY_CLIENT_ID et SPOTIPY_CLIENT_SECRET doivent être définis.\n"
                    "Crée une app sur https://developer.spotify.com/dashboard"
                )
            
            auth = SpotifyClientCredentials(
                client_id=self.client_id,
                client_secret=self.client_secret
            )
            self._client = spotipy.Spotify(auth_manager=auth)
        
        return self._client
    
    def close(self):
        """Ferme le client si nécessaire."""
        self._client = None
    
    def _get_cache_path(self, cache_key: str) -> Path:
        """Retourne le chemin du fichier cache."""
        return self._cache_dir / f"spotify_{cache_key}_{datetime.now().strftime('%Y%m%d')}.json"
    
    def _is_cache_valid(self, cache_path: Path) -> bool:
        """Vérifie si le cache est encore valide."""
        if not cache_path.exists():
            return False
        
        # Check file modification time
        age = time.time() - cache_path.stat().st_mtime
        return age < (self.cache_ttl_hours * 3600)
    
    def _read_cache(self, cache_key: str) -> Optional[List[Dict]]:
        """Lit le cache si valide."""
        cache_path = self._get_cache_path(cache_key)
        
        if not self._is_cache_valid(cache_path):
            return None
        
        try:
            with open(cache_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return None
    
    def _write_cache(self, cache_key: str, data: List[Dict]):
        """Écrit les données dans le cache."""
        cache_path = self._get_cache_path(cache_key)
        
        try:
            with open(cache_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Cache write error: {e}")
    
    def get_top_50(self, playlist_id: str = TOP_50_FRANCE_ID) -> List[Track]:
        """
        Récupère le Top 50 Spotify.
        
        Args:
            playlist_id: Spotify playlist ID (défaut: Top 50 France)
        
        Returns:
            Liste de Track
        """
        # Check cache first
        cache_data = self._read_cache(f"top50_{playlist_id}")
        if cache_data is not None:
            return [Track(**t) for t in cache_data]
        
        # Fetch from Spotify
        try:
            results = self.client.playlist_items(playlist_id, additional_types=["track"])
            
            tracks = []
            track_ids = []
            
            for item in results.get("items", []):
                track_item = item.get("track")
                if not track_item or track_item.get("type") != "track":
                    continue
                
                t = track_item
                artists = [a["name"] for a in t.get("artists", [])]
                
                # Get cover
                cover_url = None
                album = t.get("album", {})
                if album:
                    images = album.get("images", [])
                    if images:
                        cover_url = images[0].get("url")
                
                track = Track(
                    id=t.get("id", ""),
                    title=t.get("name", "Unknown"),
                    artist=artists[0] if artists else "Unknown",
                    album=album.get("name", "") if album else "",
                    duration_sec=t.get("duration_ms", 0) // 1000,
                    cover_url=cover_url,
                    popularity=t.get("popularity", 50),
                    features={},
                )
                tracks.append(track)
                track_ids.append(track.id)
            
            # Fetch audio features in batch
            if track_ids:
                features_map = self._get_audio_features(track_ids)
                for track in tracks:
                    if track.id in features_map:
                        track.features = features_map[track.id]
            
            # Cache the result
            self._write_cache(f"top50_{playlist_id}", [t.to_dict() for t in tracks])
            
            return tracks
            
        except SpotifyException as e:
            print(f"Spotify error: {e}")
            return []
    
    def search_tracks(self, query: str, limit: int = 10) -> List[Track]:
        """
        Recherche des tracks sur Spotify.
        
        Args:
            query: Requête de recherche
            limit: Nombre de résultats (max 50)
        
        Returns:
            Liste de Track
        """
        results = self.client.search(q=query, limit=limit, type="track")
        
        tracks = []
        track_ids = []
        
        for item in results.get("tracks", {}).get("items", []):
            if not item:
                continue
            
            artists = [a["name"] for a in item.get("artists", [])]
            
            cover_url = None
            album = item.get("album", {})
            if album:
                images = album.get("images", [])
                if images:
                    cover_url = images[0].get("url")
            
            track = Track(
                id=item.get("id", ""),
                title=item.get("name", "Unknown"),
                artist=artists[0] if artists else "Unknown",
                album=album.get("name", "") if album else "",
                duration_sec=item.get("duration_ms", 0) // 1000,
                cover_url=cover_url,
                popularity=item.get("popularity", 50),
                features={},
            )
            tracks.append(track)
            track_ids.append(track.id)
        
        # Fetch audio features
        if track_ids:
            features_map = self._get_audio_features(track_ids)
            for track in tracks:
                if track.id in features_map:
                    track.features = features_map[track.id]
        
        return tracks
    
    def get_track_info(self, track_id: str) -> Optional[Track]:
        """
        Récupère les infos détaillées d'une track.
        
        Args:
            track_id: Spotify track ID
        
        Returns:
            Track ou None si erreur
        """
        try:
            item = self.client.track(track_id)
            
            artists = [a["name"] for a in item.get("artists", [])]
            
            cover_url = None
            album = item.get("album", {})
            if album:
                images = album.get("images", [])
                if images:
                    cover_url = images[0].get("url")
            
            track = Track(
                id=item.get("id", ""),
                title=item.get("name", "Unknown"),
                artist=artists[0] if artists else "Unknown",
                album=album.get("name", "") if album else "",
                duration_sec=item.get("duration_ms", 0) // 1000,
                cover_url=cover_url,
                popularity=item.get("popularity", 50),
                features={},
            )
            
            # Fetch audio features
            features = self.client.audio_features([track_id])
            if features and features[0]:
                track.features = {
                    "danceability": features[0].get("danceability", 0.5),
                    "energy": features[0].get("energy", 0.5),
                    "valence": features[0].get("valence", 0.5),
                    "tempo": features[0].get("tempo", 120),
                }
            
            return track
            
        except SpotifyException:
            return None
    
    def get_audio_features(self, track_ids: List[str]) -> Dict[str, Dict[str, Any]]:
        """
        Récupère les audio features pour une liste de tracks.
        
        Args:
            track_ids: Liste de Spotify track IDs (max 100 par appel)
        
        Returns:
            Dict {track_id: features}
        """
        return self._get_audio_features(track_ids)
    
    def _get_audio_features(self, track_ids: List[str]) -> Dict[str, Dict[str, Any]]:
        """Batch fetch audio features."""
        all_features = {}
        
        for i in range(0, len(track_ids), 100):
            batch = track_ids[i:i+100]
            try:
                features = self.client.audio_features(batch)
                for feat in features:
                    if feat:
                        all_features[feat["id"]] = {
                            "danceability": feat.get("danceability", 0.5),
                            "energy": feat.get("energy", 0.5),
                            "valence": feat.get("valence", 0.5),
                            "tempo": feat.get("tempo", 120),
                            "loudness": feat.get("loudness", -10),
                            "key": feat.get("key", 0),
                            "mode": feat.get("mode", 0),
                        }
            except Exception:
                continue
        
        return all_features


# === Mock pour développement ===

def get_mock_top_50() -> List[Track]:
    """Retourne des tracks mock pour le développement."""
    mock_tracks = [
        Track(
            id=f"mock_{i}",
            title=f"Titre {i+1}",
            artist=f"Artiste {i+1}",
            album=f"Album {i+1}",
            duration_sec=180 + i * 10,
            cover_url=None,
            popularity=100 - i,
            features={"danceability": 0.5 + i*0.01, "energy": 0.6 + i*0.01}
        )
        for i in range(50)
    ]
    return mock_tracks