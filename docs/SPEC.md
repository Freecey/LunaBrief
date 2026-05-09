# LunaBrief — Spécification Technique (SPEC.md)

## 1. Overview

**Project**: LunaBrief  
**Type**: CLI tool for daily AI music briefing generation  
**Core Functionality**: Scrapes music news/charts → Generates text script → TTS audio → Mix with background music → Output MP3 file  
**Target User**: Cey (Cedric AUDRIT) — music AI distributor on YouTube/Spotify

---

## 2. Technical Stack

| Component | Technology | Source |
|-----------|------------|--------|
| Language | Python 3.11+ | - |
| HTTP Client | httpx (async) | LunaPod |
| HTML Parsing | BeautifulSoup | LunaPod |
| RSS Parsing | feedparser | - |
| Spotify API | spotipy | RecoMuse |
| TTS | MiniMax API | LunaPod |
| Audio Mixing | FFmpeg subprocess | LunaPod |
| CLI Framework | Click | LunaPod |
| UI Formatting | Rich | LunaPod |
| Config | python-dotenv | LunaPod |
| Testing | pytest + pytest-asyncio | - |

---

## 3. Project Structure

```
luna-brief/
├── src/
│   ├── __init__.py
│   ├── config.py          # Config dataclass + singleton
│   ├── cli.py             # Click commands
│   ├── scraper.py         # Web scraping (DuckDuckGo + sources)
│   ├── spotify_source.py  # Spotify API integration
│   ├── rss_source.py      # RSS feed parsing (Billboard)
│   ├── briefing_gen.py    # Script generation (template-based)
│   ├── tts.py             # TTS engine (MiniMax + mock)
│   ├── mixer.py           # Audio mixing (FFmpeg)
│   └── music_source.py    # Background music selection
├── resources/
│   └── music/             # Pre-selected ambient tracks (CC0)
│       ├── ambient_1.mp3
│       ├── ambient_2.mp3
│       └── ambient_3.mp3
├── tests/
│   ├── __init__.py
│   ├── test_config.py
│   ├── test_scraper.py
│   ├── test_briefing_gen.py
│   ├── test_tts.py
│   └── test_integration.py
├── docs/
│   └── [All planning documents]
├── briefings/             # Generated briefings output
├── cache/                 # API response cache
├── output/                # Temporary output directory
├── requirements.txt
├── pyproject.toml
└── README.md
```

---

## 4. Functionality Specification

### 4.1 Configuration (config.py)

**Config dataclass fields**:
```python
@dataclass
class Config:
    # API Keys
    minimax_api_key: Optional[str] = None
    spotify_client_id: Optional[str] = None
    spotify_client_secret: Optional[str] = None
    
    # Paths
    ffmpeg_path: str = "ffmpeg"
    output_dir: Path = Path("./output")
    cache_dir: Path = Path("./cache")
    briefings_dir: Path = Path("./briefings")
    resources_dir: Path = Path("./resources")
    
    # TTS Settings
    tts_voice: str = "luna"
    tts_speed: float = 1.0
    tts_model: str = "speech-01"
    
    # Audio Settings
    voice_volume: float = 0.8
    music_volume: float = 0.25
    output_bitrate: str = "128k"
    output_format: str = "mp3"
    
    # Cache Settings
    cache_ttl_hours: int = 6
    
    # Debug
    mock_mode: bool = False
```

**Environment variables**:
```
LUNABRIEF_MINIMAX_API_KEY=xxx
LUNABRIEF_SPOTIFY_CLIENT_ID=xxx
LUNABRIEF_SPOTIFY_CLIENT_SECRET=xxx
LUNABRIEF_MOCK=true
```

### 4.2 Spotify Source (spotify_source.py)

**Class: SpotifySource**

```python
class SpotifySource:
    def __init__(self, client_id: str, client_secret: str)
    
    def get_top_50(self, playlist_id: str = "37i9dQZEVXcJZy9K0SQ2RS") -> list[Track]
    """Returns top 50 tracks from a playlist"""
    
    def get_track_info(self, track_id: str) -> TrackInfo
    """Returns track metadata (name, artist, popularity, etc.)"""
    
    def get_audio_features(self, track_id: str) -> AudioFeatures
    """Returns audio features (danceability, energy, valence, etc.)"""
```

**Track dataclass**:
```python
@dataclass
class Track:
    id: str
    name: str
    artist: str
    album: str
    popularity: int  # 0-100
    position: int    # Chart position
    
@dataclass 
class TrackInfo:
    name: str
    artist: str
    album: str
    release_date: str
    popularity: int
```

**Cache**: Results cached in `cache/spotify_{playlist_id}_{date}.json`

### 4.3 RSS Source (rss_source.py)

**Class: RSSSource**

```python
class RSSSource:
    def __init__(self)
    
    async def fetch_billboard(self) -> list[NewsItem]
    """Fetch Billboard Hot 100 RSS feed"""
```

**NewsItem dataclass**:
```python
@dataclass
class NewsItem:
    title: str
    description: str
    pub_date: datetime
    url: str
```

### 4.4 Scraper (scraper.py)

**Class: Scraper** (from LunaPod, adapted)

```python
class Scraper:
    async def search(self, query: str, limit: int = 5) -> list[SearchResult]
    async def scrape_url(self, url: str) -> Optional[ContentSnippet]
    async def search_and_scrape(self, query: str, limit: int = 5) -> list[ContentSnippet]
```

### 4.5 Briefing Generator (briefing_gen.py)

**Class: BriefingGenerator**

```python
class BriefingGenerator:
    def generate(
        self,
        spotify_data: list[Track],
        news_data: list[NewsItem],
        date: date
    ) -> PodcastScript
```

**Script structure**:
```python
@dataclass
class PodcastScript:
    date: date
    duration_min: int
    intro: str
    hot_tracks: list[str]  # Formatted track listings
    news: list[str]        # Formatted news
    outro: str
    
    def to_text() -> str  # Full script as string
    def to_markdown() -> str  # Formatted for reading
```

**Template**:
```
Bonjour, voici votre briefing musical du {date}.

TITRES CHAUDS
1. {track_name} - {artist} (Position: {position}, Popularité: {popularity})
2. ...

À SURVEILLER
- {track_name} qui monte dans les charts
- ...

En résumé, le Top 3 cette semaine:
1. {top_1}
2. {top_2}
3. {top_3}

Bonne écoute !
```

### 4.6 TTS Engine (tts.py)

**Class: TTSEngine** (from LunaPod)

```python
class TTSEngine:
    async def synthesize(
        self, 
        text: str, 
        output_dir: Path,
        voice: str = "luna"
    ) -> list[VoiceSegment]
```

**VoiceSegment dataclass**:
```python
@dataclass
class VoiceSegment:
    text: str
    file_path: Path
    duration_sec: float
    index: int
```

**Behavior**:
- If `mock_mode=True`: Creates valid WAV files with silence
- If API fails: Logs error, returns empty list
- Chunk text at 500 chars to respect API limits

### 4.7 Music Source (music_source.py)

**Class: MusicSource**

```python
class MusicSource:
    def __init__(self, resources_dir: Path)
    
    def get_background_track(self) -> Path:
    """Returns path to a background music file (CC0)"""
    
    def list_available() -> list[Path]:
    """Lists all available background tracks"""
```

**Selection**: Random from available tracks in `resources/music/`

### 4.8 Audio Mixer (mixer.py)

**Class: AudioMixer** (from LunaPod)

```python
class AudioMixer:
    def mix(
        self,
        voice_files: list[Path],
        music_file: Optional[Path],
        output_path: Path,
        voice_volume: float = 0.8,
        music_volume: float = 0.25
    ) -> Path
```

**Behavior**:
- Concatenates all voice files
- Applies volume adjustment
- Mixes with music if provided
- Normalizes to -16 LUFS
- Outputs MP3 at 128kbps

### 4.9 CLI (cli.py)

**Commands**:

```bash
# Generate briefing
lunabrief run [--topic TOPIC] [--output DIR] [--mock]

# Preview script (text only)
lunabrief preview [--script FILE]

# Show configuration
lunabrief config [--set KEY=VALUE]

# Help
lunabrief --help
```

**Output format**:
```
🎵 LunaBrief — Daily Music Briefing

➜ Scraping Fetching music charts...
✓ 50 tracks retrieved from Spotify

➜ Generating Creating briefing script...
✓ Script ready (4 min 30 sec)

➜ TTS Synthesizing voice...
✓ 8 audio segments generated

➜ Music Selecting background track...
✓ ambient_2.mp3 selected

➜ Mixing Combining audio...
✓ briefing_2024-05-09.mp3 created

========================================
✓ BRIEFING READY!

📄 Script: briefings/2024-05-09_briefing.txt
🎙️ Audio: briefings/2024-05-09_briefing.mp3
⏱️ Duration: 4 min 30 sec
```

---

## 5. Data Flow

```
┌─────────────────┐
│  Spotify API    │ → Track list (Top 50)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  RSS (Billboard)│ → News items
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ BriefingGenerator│ → PodcastScript (text)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  TTS Engine     │ → Voice segments (WAV)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  MusicSource    │ → Background track (MP3)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  AudioMixer     │ → Final briefing (MP3)
└─────────────────┘
```

---

## 6. Error Handling

| Error | Handling | User Message |
|-------|----------|--------------|
| Spotify auth fail | Raise error | "Spotify credentials invalid" |
| Spotify rate limit | Use cache | "Using cached data (rate limited)" |
| TTS API fail | Mock mode fallback | "TTS unavailable, text mode" |
| FFmpeg not found | Validate at startup | "FFmpeg not found, install or check path" |
| No content found | Return error | "No content found, check sources" |

---

## 7. File Naming Convention

```
briefings/
└── YYYY-MM-DD_briefing.mp3    # Audio output
└── YYYY-MM-DD_briefing.txt     # Script transcript

cache/
└── spotify_{playlist_id}_{date}.json
└── rss_{source}_{date}.json
```

---

## 8. Acceptance Criteria

### AC1: Configuration
- [ ] `lunabrief config` displays current configuration
- [ ] Environment variables are loaded correctly
- [ ] Missing required keys produce clear error

### AC2: Spotify Integration
- [ ] `SpotifySource.get_top_50()` returns 50 tracks
- [ ] Tracks include: name, artist, position, popularity
- [ ] Cache is created and reused within TTL

### AC3: Briefing Generation
- [ ] Script includes: date, hot tracks, news, outro
- [ ] Script is in French
- [ ] Duration estimate is accurate (±30 sec)

### AC4: TTS Generation
- [ ] Voice segments are created
- [ ] Segments are playable WAV files
- [ ] Mock mode creates valid silent WAV files

### AC5: Audio Mixing
- [ ] Final MP3 is playable
- [ ] Voice is dominant over music
- [ ] Volume is consistent across segments

### AC6: CLI Commands
- [ ] `lunabrief run` completes full pipeline
- [ ] `lunabrief preview` shows script text
- [ ] `lunabrief --help` shows all commands

### AC7: Output Files
- [ ] MP3 file is created in briefings/ directory
- [ ] TXT transcript is created alongside MP3
- [ ] Files are named with correct date format

---

## 9. Testing Requirements

### Unit Tests
- `test_config.py`: Config loading, env var parsing
- `test_scraper.py`: Mock HTTP responses
- `test_briefing_gen.py`: Template rendering
- `test_tts.py`: Chunking, mock file creation

### Integration Tests
- `test_integration.py`: Full pipeline with mocked APIs

### Manual Testing
- Run `lunabrief run --mock` and verify output
- Run `lunabrief run` (real API) and verify quality

---

## 10. Dependencies

```
httpx>=0.27.0
beautifulsoup4>=4.12.0
feedparser>=6.0.0
spotipy>=2.23.0
python-dotenv>=1.0.0
click>=8.1.0
rich>=13.0.0
pytest>=8.0.0
pytest-asyncio>=0.23.0
```

---

## 11. Exit Criteria

LunaBrief is complete when:
1. `lunabrief run` produces a valid MP3 file in `./briefings/`
2. `lunabrief run --mock` works without any API keys
3. All unit tests pass with `pytest`
4. Script is in French and sounds natural when read aloud
5. Cey can run the tool without documentation

---

*Spécification technique — document vivant, mis à jour pendant le développement*