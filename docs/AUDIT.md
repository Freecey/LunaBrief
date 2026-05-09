# LunaBrief — Audit Code Existant

## 1. Vue d'ensemble des Projets Existants

| Project | Size | Primary Function | Reusable Components |
|---------|------|------------------|---------------------|
| RecoMuse | ~820KB | Recommendation engine + CLI | Spotify connector, CLI Rich, scanner |
| LunaTag | ~708KB | Audio metadata tagging | Audio analysis, genre classification |
| LunaWave | ~520KB | Audio features extraction | Audio processing, waveform |
| LunaPod | ~600KB | Podcast generator (SCRAPER + TTS + MIX) | scraper.py, tts.py, mixer.py, config.py, cli.py |

**LunaPod est le plus pertinent pour LunaBrief** — même workflow: scraping → script generation → TTS → audio mixing.

---

## 2. Composants Reusables depuis LunaPod

### 2.1 scraper.py (✓ Directement Reusable)

```python
# LunaPod/src/scraper.py — 265 lignes
# Pattern: async httpx + BeautifulSoup, DuckDuckGo search
# Classes: Scraper, SearchResult, ContentSnippet
```

**Ce qui est directement usable**:
- `Scraper` class complète avec méthodes async
- `search(query, limit)` — DuckDuckGo HTML search
- `scrape_url(url)` — Extraction contenu depuis URL
- `search_and_scrape(query, limit)` — Combo recherche + scraping
- `save_to_file()` / `load_from_file()` — Persistence JSON
- `_clean_html_content()` — Nettoyage texte

**Adaptations nécessaires pour LunaBrief**:
- Changement User-Agent vers "LunaBrief/1.0"
- Ajout sources music-specific (Spotify API, Billboard RSS)
- Filter contenu pour garder que relevant music news

**Fichier source**: `/home/cedric/projects/luna-pod/src/scraper.py` (8949 bytes)

### 2.2 tts.py (✓ Directement Reusable)

```python
# LunaPod/src/tts.py — 250 lignes
# Pattern: async httpx calls, MiniMax API, fallback mock mode
# Classes: TTSEngine, VoiceSegment
```

**Ce qui est directement usable**:
- `TTSEngine` class avec provider MiniMax
- `_minimax_tts()` — Appels API MiniMax TTS
- `_chunk_text()` — Découpage texte pour limites API
- `_mock_synthesize()` — Mode dev avec fichiers WAV valides
- `synthesize_sync()` — Helper synchrone

**Adaptations nécessaires pour LunaBrief**:
- Voice ID "luna" peut être gardé (MiniMax supporte)
- Ajouter support ElevenLabs comme fallback
- Paramètres de qualité (sample_rate 16k vs 44.1k pour podcast)

**Fichier source**: `/home/cedric/projects/luna-pod/src/tts.py` (8564 bytes)

### 2.3 mixer.py (✓ Directement Reusable)

```python
# LunaPod/src/mixer.py — 223 lignes
# Pattern: subprocess FFmpeg, audio mixing
# Classes: AudioMixer
```

**Ce qui est directement usable**:
- `AudioMixer.mix()` — Voix + musique de fond
- `_create_concat_list()` — Préparation pour FFmpeg concat
- `_run_ffmpeg()` — Wrapper subprocess avec error handling
- `normalize()` — Loudness normalization
- `get_duration()` — Parse durée depuis stderr

**Adaptations nécessaires pour LunaBrief**:
- Volume voice vs music balances peuvent être ajustés
- Output format: MP3 128kbps pourBriefing (podcast standard)

**Fichier source**: `/home/cedric/projects/luna-pod/src/mixer.py` (7725 bytes)

### 2.4 config.py (✓ Directement Reusable)

```python
# LunaPod/src/config.py — 116 lignes
# Pattern: dotenv, dataclass Config, singleton get_config()
```

**Ce qui est directement usable**:
- `Config` dataclass avec tous les settings
- `load_config()` — Chargement depuis .env
- `validate_config()` — Validation FFmpeg + API keys
- `get_config()` — Singleton pattern

**Adaptations nécessaires pour LunaBrief**:
- Ajouter champs pour Spotify credentials
- Ajouter champs pour briefing schedule
- Renommer variables `LUNAPOD_*` → `LUNABRIEF_*`

**Fichier source**: `/home/cedric/projects/luna-pod/src/config.py` (2987 bytes)

### 2.5 cli.py (✓ Pattern Reusable)

```python
# LunaPod/src/cli.py — 392 lignes
# Pattern: Click CLI, Rich console output, command groups
```

**Ce qui est directement usable**:
- Click command structure avec `@click.group()`
- `print_header()`, `print_step()`, `print_success()`, `print_error()`
- `generate` command avec options (duration, output, voice, mock)
- `preview` command pour afficher script
- `scrape` command pour test scraping
- `interactive` mode

**Adaptations nécessaires pour LunaBrief**:
- Nouvelles commandes: `run` (daily brief), `config`, `status`
- Supprimer commandes music generation (LunaPod specific)
- Ajouter options pour sources, topics spécifiques

**Fichier source**: `/home/cedric/projects/luna-pod/src/cli.py` (13410 bytes)

---

## 3. Composants depuis RecoMuse

### 3.1 spotify_connector.py (⚠️ Partialement Reusable)

```python
# RecoMuse/src/spotify_connector.py — 426 lignes
# Pattern: spotipy, OAuth Client Credentials
```

**Ce qui est reusable**:
- `SpotifyConnector` class avec auth flow
- `_get_client_credentials()` — OAuth token generation
- `get_playlist_tracks()` — Récupération tracks playlist
- `get_audio_features()` — Audio features pour tracks

**Adaptations nécessaires**:
- Pas directement — RecoMuse fait recommandation, LunaBrief fait briefing
- Intégrer dans un nouveau `music_source.py` qui combine Spotify + RSS + scraping
- Pattern d'auth à copier mais logique différente

**Fichier source**: `/home/cedric/projects/recomuse/src/spotify_connector.py` (15723 bytes)

### 3.2 cli.py (⚠️ Pattern Reusable)

**Structure CLI RecoMuse utilise argparse vs Click pour LunaPod**  
**Recommendation**: Garder le pattern Click de LunaPod (plus clean)

### 3.3 scanner.py (✗ Non Reusable)

**Purpose**: Scan local files pour extraction metadata  
**Pourquoi pas**: LunaBrief scrape remote sources, pas de scan local

---

## 4. Composants depuis LunaTag

### 4.1 audio_analyzer.py (✗ Non Pertinent)

**Purpose**: Analyze audio files pour extraction features  
**Pourquoi pas**: LunaBrief ne fait pas d'analyse audio, juste generation

### 4.2 genre_classifier.py (✗ Non Pertinent)

**Purpose**: Classify genre depuis audio fingerprint  
**Pourquoi pas**: Même raison

---

## 5. Composants depuis LunaWave

### 5.1 audio_features.py (✗ Non Pertinent)

**Purpose**: Extract audio features (spectrogram, waveform)  
**Pourquoi pas**: LunaBrief génère audio, n'analyse pas

---

## 6. script_gen.py — Analyse Complète

LunaPod a un `script_gen.py` mais pour des podcasts généralistes. LunaBrief nécessite un generator spécialisé musique.

**À créer**:
```python
class MusicBriefingGenerator:
    """Génère des briefings musicaux structurés."""
    
    # Sections fixes:
    # - "Titres Chauds" (Top 5 tracks qui montent)
    # - "Nouvelles de la Semaine" (2-3 news)
    # - "À Surveiller" (artistes/titres émergents)
    
    def generate(self, spotify_data, news_data, duration_min) -> BriefingScript:
        ...
```

**Pattern à garder de script_gen.py**:
- `ScriptSection` dataclass
- `to_text()` pour output
- Duration estimation
- Templates pour hooks/welcome

---

## 7. Patterns Techniques à Conserver

### 7.1 Async Pattern (LunaPod)
```python
async def main():
    scraper = Scraper()
    try:
        contents = await scraper.search_and_scrape(query)
    finally:
        await scraper.close()
```

### 7.2 Config Singleton (LunaPod)
```python
_config: Optional[Config] = None

def get_config() -> Config:
    global _config
    if _config is None:
        _config = load_config()
    return _config
```

### 7.3 FFmpeg Subprocess (LunaPod)
```python
def _run_ffmpeg(self, args: list[str]) -> subprocess.CompletedProcess:
    try:
        result = subprocess.run([self.ffmpeg_path] + args, ...)
        return result
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"FFmpeg error: {e.stderr}")
```

### 7.4 Rich CLI Helpers (LunaPod)
```python
from rich.console import Console
from rich.panel import Panel

console = Console()

def print_header():
    console.print(Panel.fit("[bold magenta]🎙️ LunaBrief[/bold magenta]", ...))
```

---

## 8. Dette Technique Identifiée

### 8.1 TTS MiniMax API Change
**Issue**: L'API MiniMax TTS dans LunaPod utilise `/v1/t2a_v2` qui pourrait avoir changé  
**Action**: Vérifier documentation MiniMax actuelle avant implémentation

### 8.2 Error Handling Fragile
**Issue**: Les try/except dans LunaPod sont parfois trop broad  
**Action**: Ajouter retry logic plus robuste avec exponential backoff

### 8.3 No Test Coverage
**Issue**: LunaPod n'a pas de tests automatisés visibles  
**Action**: LunaBrief doit avoir tests dès le début (pytest)

### 8.4 Hardcoded Paths
**Issue**: Certains paths sont hardcodés (e.g., `config.output_dir / "tts"`)  
**Action**: Utiliser Path everywhere, pas de strings

---

## 9. Decision Matrix

| Composant | Source | Status | Action |
|-----------|--------|--------|--------|
| scraper.py | LunaPod | ✓ Ready | Copy + adapt for music sources |
| tts.py | LunaPod | ✓ Ready | Copy + add ElevenLabs fallback |
| mixer.py | LunaPod | ✓ Ready | Copy directly |
| config.py | LunaPod | ✓ Ready | Copy + add Spotify config |
| cli.py | LunaPod | ✓ Ready | Copy pattern + new commands |
| spotify_connector.py | RecoMuse | ⚠️ Partial | Copy auth pattern only |
| script_gen.py | LunaPod | ✓ Ready | Adapt for music briefing |
| music_source.py | New | — | Create new component |

**Total reusable**: ~70% du code nécessaire peut venir des projets existants  
**Effort d'adaptation estimé**: 2-3 jours pour intégration + adaptation

---

## 10. Plan d'Intégration

### Phase 0 (Setup)
1. Créer structure projet LunaBrief (copier pattern LunaPod)
2. Adapter config.py pour LunaBrief
3. Setup tests pytest

### Phase 1 (Core)
1. Adapter scraper.py pour music sources (Spotify API + RSS)
2. Créer music_source.py pour données charts
3. Créer briefing_generator.py (script generation music-specific)

### Phase 2 (Audio)
1. Copier tts.py + mixer.py depuis LunaPod
2. Ajouter ElevenLabs fallback
3. Integration + tests

### Phase 3 (CLI)
1. Adapter cli.py pour commands LunaBrief
2. Ajouter `run`, `preview`, `config`
3. Tests d'integration

### Phase 4 (Validation)
1. Test complet du pipeline
2. Validation qualité audio output
3. Documentation