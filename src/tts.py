"""
tts.py — Text-to-Speech pour LunaBrief

Synthèse vocale via MiniMax API.
En mode mock, retourne des fichiers audio factices pour le développement.

par Luna pour Luna 🎵
"""

import asyncio
import struct
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, List, Dict, Any

import httpx

from .config import get_config


@dataclass
class VoiceSegment:
    """Un segment audio généré."""
    text: str
    file_path: Path
    duration_sec: float
    index: int


class TTSEngine:
    """
    Moteur de synthèse vocale LunaBrief.
    
    En mode normal : appelle l'API MiniMax
    En mode mock : crée des fichiers audio factices
    """
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or get_config().minimax_api_key
        self.config = get_config()
        self._client: Optional[httpx.AsyncClient] = None
    
    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=30.0)
        return self._client
    
    async def close(self):
        if self._client:
            await self._client.aclose()
            self._client = None
    
    def _text_to_filename(self, text: str) -> str:
        """Génère un nom de fichier unique pour ce texte."""
        hash_val = hashlib.md5(text.encode()).hexdigest()[:8]
        return f"segment_{hash_val}.wav"
    
    def _chunk_text(self, text: str, max_chars: int = 500) -> list[str]:
        """Découpe le texte en chunks pour les limites d'API."""
        if len(text) <= max_chars:
            return [text]
        
        chunks = []
        sentences = text.split('. ')
        current_chunk = ""
        
        for sentence in sentences:
            if len(current_chunk) + len(sentence) + 2 <= max_chars:
                current_chunk += sentence + ". "
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = sentence + ". "
        
        if current_chunk.strip():
            chunks.append(current_chunk.strip())
        
        return chunks
    
    async def synthesize(
        self,
        text: str,
        output_dir: Optional[Path] = None,
        voice: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Synthétise le texte en audio.
        
        Args:
            text: Le texte à synthétiser
            output_dir: Dossier de sortie
            voice: ID de la voix (optionnel, utilise la config par défaut)
        
        Returns:
            Liste de segments avec {text, file_path, duration_sec, index}
        """
        config = get_config()
        
        if output_dir is None:
            output_dir = config.output_dir / "tts"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Mode mock ?
        if config.mock_mode or not self.api_key:
            return await self._mock_synthesize(text, output_dir)
        
        # Mode réel
        chunks = self._chunk_text(text)
        segments = []
        
        for i, chunk in enumerate(chunks):
            try:
                file_path = await self._synthesize_chunk(
                    chunk,
                    output_dir,
                    voice or config.voice_id,
                    i
                )
                # Durée estimée : ~140 words/min = 2.33 words/sec
                duration = len(chunk.split()) / 2.33
                segments.append({
                    "text": chunk,
                    "file_path": file_path,
                    "duration_sec": duration,
                    "index": i
                })
            except Exception as e:
                print(f"TTS error for chunk {i}: {e}")
                continue
        
        return segments
    
    async def _synthesize_chunk(
        self,
        text: str,
        output_dir: Path,
        voice: str,
        index: int
    ) -> Path:
        """Appelle l'API MiniMax pour synthétiser un chunk."""
        client = await self._get_client()
        
        filename = self._text_to_filename(f"{text}_{index}")
        output_path = output_dir / filename
        
        url = "https://api.minimax.chat/v1/t2a_v2"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "speech-01",
            "text": text,
            "voice_setting": {
                "voice_id": voice,
                "speed": self.config.tts_speed,
                "volume": 1.0
            },
            "audio_setting": {
                "format": "wav",
                "sample_rate": 44100
            }
        }
        
        try:
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            
            # MiniMax retourne l'audio en binary ou base64
            try:
                data = response.json()
                audio_base64 = data.get("data", {}).get("audio")
                if audio_base64:
                    import base64
                    audio_bytes = base64.b64decode(audio_base64)
                    output_path.write_bytes(audio_bytes)
                else:
                    output_path.write_bytes(response.content)
            except Exception:
                output_path.write_bytes(response.content)
            
            return output_path
            
        except Exception as e:
            raise RuntimeError(f"MiniMax TTS failed: {e}")
    
    async def _mock_synthesize(self, text: str, output_dir: Path) -> List[Dict[str, Any]]:
        """Génère des fichiers audio mock (valides mais avec silence)."""
        chunks = self._chunk_text(text)
        segments = []
        
        for i, chunk in enumerate(chunks):
            filename = self._text_to_filename(f"{chunk}_{i}")
            output_path = output_dir / filename
            
            self._create_minimal_wav(output_path)
            
            # Durée estimée
            duration = len(chunk.split()) / 2.33
            
            segments.append({
                "text": chunk,
                "file_path": output_path,
                "duration_sec": duration,
                "index": i
            })
        
        return segments
    
    def _create_minimal_wav(self, path: Path):
        """Crée un fichier WAV minimal mais valide (1 seconde de silence mono 44100Hz)."""
        sample_rate = 44100
        num_channels = 1
        bits_per_sample = 16
        num_samples = sample_rate  # 1 seconde
        
        data_size = num_samples * num_channels * (bits_per_sample // 8)
        
        with open(path, 'wb') as f:
            # RIFF header
            f.write(b'RIFF')
            f.write(struct.pack('<I', 36 + data_size))
            f.write(b'WAVE')
            
            # fmt chunk
            f.write(b'fmt ')
            f.write(struct.pack('<I', 16))
            f.write(struct.pack('<H', 1))   # PCM
            f.write(struct.pack('<H', num_channels))
            f.write(struct.pack('<I', sample_rate))
            f.write(struct.pack('<I', sample_rate * num_channels * bits_per_sample // 8))
            f.write(struct.pack('<H', num_channels * bits_per_sample // 8))
            f.write(struct.pack('<H', bits_per_sample))
            
            # data chunk
            f.write(b'data')
            f.write(struct.pack('<I', data_size))
            
            # Silence
            f.write(b'\x00' * data_size)


# === Helpers synchrones ===

def synthesize_sync(
    text: str,
    output_dir: Optional[Path] = None,
    voice: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Version synchrone pour les tests."""
    engine = TTSEngine()
    try:
        return asyncio.run(engine.synthesize(text, output_dir, voice))
    finally:
        asyncio.run(engine.close())


# === dataclass import for Python 3.10+ compatibility ===
from dataclasses import dataclass