# LunaBrief — Recherche Web

## 1. Sources de Scrapping Musical

### 1.1 Spotify API (Charts & Metrics)

**API Endpoint**: Spotify Web API  
**Documentation**: https://developer.spotify.com/documentation/web-api  

**Endpoints utiles pour LunaBrief**:
- `GET /charts` - Daily Top 50 (si disponible via public endpoints)
- `GET /playlists/{id}/tracks` - Playlist tracks (via playlist ID)
- `GET /tracks/{id}/audio-features` - Audio features (danceability, energy, etc.)

**Authentication**: OAuth 2.0 Client Credentials Flow  
**Limits**: 500 requests/hour per app  
**Cost**: FREE (Spotify Developer account)

**Limitation connue**: Il n'existe pas de endpoint "charts" public officiel. À la place:
- Utiliser playlists "Top 50" prédéfinies par région
- Playlist IDs connus:
  - Global: `37i9dQZEVXcJZy9K0SQ2RS` (Global Top 50)
  - France: `37i9dQZEVXIRV5Ms1fEIIR`
  
**Pattern reusable depuis RecoMuse**:
```python
# spotify_connector.py de RecoMuse
# Deja implémenté avec SpotifyClientCredentials flow
# Pattern à copier pour LunaBrief
```

### 1.2 Billboard RSS

**Source**: https://www.billboard.com/feed/  
**Type**: RSS Feed (XML)  
**Updates**: Hebdomadaire (Hot 100) + daily pour certains charts

**Avantage**: RSS gratuit et stable  
**Inconvénient**: Format RSS limited, peu de métadonnées détaillées

**Options RSS**:
- Hot 100 RSS: `https://www.billboard.com/feed/`
- Charts RSS disponibles pour plusieurs categories

**Parsing**: `feedparser` library Python

### 1.3 MusicTech News

**Source**: https://musictech.com/news/  
**Type**: Web scraping direct (BeautifulSoup)  
**Updates**: Quotidien

**Avantage**: Contenu approfondi sur l'industrie musicale  
**Inconvénient**: Anti-scraping possible, nécessite user-agent rotation

**Pattern depuis LunaPod**:
```python
# scraper.py de LunaPod
# Deja implémenté avec httpx + BeautifulSoup
# Pattern à copier pour LunaBrief
```

### 1.4 Alternative Sources

| Source | Type | Coût | Fiabilité | Notes |
|--------|------|------|-----------|-------|
| Spotify API | REST | Gratuit | Haute | Client Credentials flow |
| Billboard RSS | RSS | Gratuit | Moyenne | Updates hebdomadaires |
| MusicTech | Scraping | Gratuit | Moyenne | Peut être bloquant |
| Last.fm API | REST | Gratuit | Haute | Charts et tags |
| Deezer API | REST | Gratuit | Haute | Charts par pays |

---

## 2. TTS Comparison

### 2.1 MiniMax TTS

**API**: https://api.minimax.chat/v1/t2a_v2  
**Models**: `speech-01`, `speech-02`  
**Voix**: Multiple voix chinoises et internationales

**Pricing** (estimation):
- ~$0.015/minute pour speech-01
- speech-02 plus cher mais meilleure qualité

**Quality**: 
- Score MOS estimé: 4.0/5
- Bonne intelligibilité
- Support Mandarin et Anglais
- French quasi inexistant

**Pros**:
- Intégration avec autres services MiniMax (image, video)
- Affordable
- Latence acceptable

**Cons**:
- Voix françaises limitées
- Documentation en anglais/chinois
- Support intermittent

### 2.2 ElevenLabs

**API**: https://api.elevenlabs.io/v1/text-to-speech  
**Voix**: Très large bibliothèque, voix ultra-réalistes

**Pricing**:
- ~$0.30/minute (voix standard)
- $0.60/minute (voix "premium")

**Quality**:
- Score MOS estimé: 4.5/5
- Meilleure qualité pour l'anglais
- Français correct (voix "Claire", "Antoine")

**Pros**:
- Voix très naturelles
- Grand choix de voix
- API stable et bien documentée

**Cons**:
- Plus cher que MiniMax (20x)
- Pas d'autres services IA (image, video)

### 2.3 Google Cloud TTS

**API**: https://cloud.google.com/text-to-speech  
**Voix**: Standard et WaveNet

**Pricing**:
- ~$0.016/minute (standard)
- ~$0.021/minute (WaveNet)

**Quality**:
- Score MOS: 4.0/5
- Bon support multilingue

**Cons**:
- Setup GCP required
- Configuration plus complexe

### 2.4 Comparison Summary

| Provider | Quality (EN) | Quality (FR) | Price | Latency | Recommendation |
|----------|--------------|--------------|-------|---------|----------------|
| MiniMax | 4.0/5 | 3.5/5 | $0.015/min | Fast | ✓ Primary (budget) |
| ElevenLabs | 4.5/5 | 4.0/5 | $0.30/min | Medium | ✓ Premium fallback |
| Google TTS | 4.0/5 | 4.0/5 | $0.016/min | Medium | Option if needed |
| AWS Polly | 4.0/5 | 4.0/5 | $0.012/min | Fast | Option |

**Recommendation LunaBrief**:
- **Primary**: MiniMax (budget) avec voice_id adapté
- **Fallback**: ElevenLabs (quality) si budget OK
- French voice à trouver sur ElevenLabs si qualité critique

---

## 3. Background Music Generation

### 3.1 MiniMax Music Generation

**API**: MiniMax Music API (music-2.6模型)  
**Documentation**: Non publique, via service MiniMax

**Capacités**:
- Generate instrumental ambient music
- Styles: ambient, cinematic, lo-fi, etc.
- Duration control

**Pricing**: Included in MiniMax API quota

**Quality Assessment**:
- Suitable for: background podcast music
- Not suitable for: foreground music, commercial use
- Loops assez bien pour podcast de 5-10 min

**Limitation**: Music generation très récent, pas de garantie de qualité constante

### 3.2 Alternative Background Music Sources

| Source | Type | Cost | Quality | License |
|--------|------|------|---------|---------|
| MiniMax music-2.6 | AI Generation | Included | Variable | Commercial (check) |
| Freesound | Library | Free | Variable | CC0/CC-BY |
| Pixabay Music | Library | Free | Good | Pixabay License |
| Artlist | Subscription | $25/yr | Excellent | Commercial |
| Epidemic Sound | Subscription | $15/mo | Excellent | Commercial |

**Recommendation LunaBrief**:
- Phase 1 (MVP): Utiliser MiniMax music-2.6 si disponible
- Phase 2: Fallback vers Pixabay (gratos, license libre)
- Phase 3: Considerer Artlist si usage professionnel

---

## 4. Audio Processing Tools

### 4.1 FFmpeg

**Status**: Already installed on target system  
**Path**: `ffmpeg` (system PATH)

**Commands needed for LunaBrief**:
```bash
# Concatenate audio files
ffmpeg -f concat -safe 0 -i list.txt -c copy output.wav

# Adjust volume
ffmpeg -i input.wav -af "volume=0.8" output.wav

# Mix two audio tracks
ffmpeg -i voice.wav -i music.wav -filter_complex amix=inputs=2:duration=longest output.mp3

# Normalize loudness
ffmpeg -i input.mp3 -af loudnorm=I=-16:TP=-1.5:LRA=11 output.mp3

# Convert to MP3
ffmpeg -i input.wav -b:a 128k output.mp3
```

**Key insight**: FFmpeg subprocess pattern from LunaPod/mixer.py est directement reusable.

### 4.2 Python Audio Libraries

| Library | Use Case | Status | Notes |
|---------|----------|--------|-------|
| pydub | Audio manipulation | Optional | Plus simple que subprocess |
| soundfile | File I/O | Optional | Lecture/écriture WAV |
| numpy | Audio processing | Optional | Pour manipulations avancées |

**Recommendation**: Stick with subprocess + FFmpeg (pattern LunaPod). Plus stable, moins de dépendances.

---

## 5. API Keys Required

### Minimum pour MVP

| API | Required | Cost | Purpose |
|-----|----------|------|---------|
| MiniMax API Key | YES | ~$5-10/month | TTS + Music generation |
| Spotify Client ID/Secret | YES | Free | Charts data |
| Billboard RSS | NO | Free | News source |
| MusicTech Scraping | NO | Free | News source |

### Optional

| API | Purpose | Cost |
|-----|---------|------|
| ElevenLabs | Premium TTS fallback | $5-15/month |
| Spotify User Token | User playlists | Free (dev account) |

---

## 6. Recommendations Finales

### Architecture TTS + Music
1. **TTS Primary**: MiniMax (budget) avec mode mock si API unavailable
2. **TTS Fallback**: ElevenLabs si qualité insuffisante
3. **Music Primary**: MiniMax music-2.6 (si dispo)
4. **Music Fallback**: Fichier local pré-téléchargé (Pixabay)

### Sources Scrapping
1. **Primary**: Spotify API (charts via playlists)
2. **Secondary**: Billboard RSS (news)
3. **Tertiary**: MusicTech scraping (news)

### Error Handling Strategy
- Retry 3x avec exponential backoff
- Fallback vers mock data si source down
- Graceful degradation: briefing text-only si TTS fail
- Cache local des résultats pour éviter requêtes redondantes