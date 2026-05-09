# LunaBrief — Pipeplan & Plan d'Exécution

## 1. Vue d'ensemble des Phases

```
Phase 0: Setup Projet        (Day 1, 2)
Phase 1: Scraping Core       (Day 3, 4)
Phase 2: Script Generation    (Day 5, 6)
Phase 3: TTS Integration      (Day 7, 8)
Phase 4: Music Background     (Day 9, 10)
Phase 5: Mix FFmpeg           (Day 11, 12)
Phase 6: CLI + Polish        (Day 13, 14)
Phase 7: Tests + Doc         (Day 15, 16)
```

**Total estimé**: 16 jours (version conservative)

---

## 2. Phase 0: Setup Projet

### Objectif
Créer la structure projet LunaBrief, prêt pour implémentation.

### Tâches

#### Tâche 0.1: Structure du projet
```
luna-brief/
├── src/
│   ├── __init__.py
│   ├── config.py          # Configuration (from LunaPod)
│   ├── cli.py             # Command line interface
│   ├── scraper.py        # Web scraping (adapted from LunaPod)
│   ├── spotify_source.py # Spotify API connector (from RecoMuse)
│   ├── briefing_gen.py   # Script generation (music-specific)
│   ├── tts.py            # Text-to-Speech (from LunaPod)
│   ├── mixer.py          # Audio mixing (from LunaPod)
│   └── music_source.py   # Background music (Pixabay/MiniMax)
├── tests/
│   ├── __init__.py
│   ├── test_config.py
│   ├── test_scraper.py
│   ├── test_briefing_gen.py
│   └── test_integration.py
├── docs/
│   ├── CDC.md
│   ├── RESEARCH.md
│   ├── AUDIT.md
│   ├── CHALLENGES.md
│   ├── PLAN.md
│   └── SPEC.md
├── output/                 # Default output directory
├── cache/                 # Cache for API responses
├── requirements.txt
├── pyproject.toml
└── README.md
```

**Exit Criteria**: 
- `ls -la luna-brief/` retourne la structure ci-dessus
- `python -m src.cli --help` fonctionne

#### Tâche 0.2: Configuration (config.py adapted)
- Copier depuis LunaPod/src/config.py
- Renommer `LUNAPOD_*` → `LUNABRIEF_*`
- Ajouter champs Spotify credentials
- Ajouter champs cache directory

**Exit Criteria**: 
- `from src.config import get_config` works
- `python -m src.cli config` affiche la config

#### Tâche 0.3: Setup virtual environment + dependencies
```
uv venv .venv
source .venv/bin/activate
uv pip install httpx beautifulsoup4 feedparser spotipy python-dotenv click rich pytest pytest-asyncio
```

**Exit Criteria**:
- `python -c "import httpx, bs4, feedparser, spotipy"` fonctionne
- `pytest --version` fonctionne

#### Tâche 0.4: Git repository
```bash
cd ~/projects/luna-brief
git init
git add .
git commit -m "Initial LunaBrief structure"
```

**Exit Criteria**:
- `git log` montre le commit initial
- `.gitignore` excludes `__pycache__/`, `.venv/`, `cache/`

---

## 3. Phase 1: Scraping Core

### Objectif
Avoir scraping fonctionnel avec Spotify charts comme source principale.

### Tâches

#### Tâche 1.1: Spotify Source (spotify_source.py)
- Importer pattern depuis RecoMuse (spotify_connector.py)
- Adapter pour LunaBrief:获取 charts via playlists
- Implémenter:
  - `get_top_50(playlist_id)` → liste tracks
  - `get_track_features(track_id)` → audio features
  - Cache local avec TTL 6h

**Exit Criteria**:
- `python -c "from src.spotify_source import SpotifySource; s = SpotifySource(); print(s.get_top_50())"` retourne une liste

#### Tâche 1.2: RSS Source (rss_source.py) - OPTIONAL Phase 2
- Skip pour MVP (focus Spotify only)
- Prévoir interface pour addition future

**Exit Criteria**: N/A (skip)

#### Tâche 1.3: Main Scraper (scraper.py adapted)
- Adapter depuis LunaPod/scraper.py
- garder DuckDuckGo search pour fallback
- Refocus sur sources music-specific
- Ajouter méthodes pour sources multiples

**Exit Criteria**:
- `python -m src.cli scrape "music news"` retourne du contenu

#### Tâche 1.4: Source aggregation (music_source.py)
- Combine les données des sources
- Génère un payload structuré pour briefing_gen

**Exit Criteria**:
- `music_source.py` retourne dict avec `charts`, `news`, `trends`

**Audit Point 1**: Est-ce que le scraping Spotify fonctionne avec les credentials? Est-ce que le cache fonctionne?

---

## 4. Phase 2: Script Generation

### Objectif
Générer un script structuré pour le briefing musical.

### Tâches

#### Tâche 2.1: Briefing Generator (briefing_gen.py)
- Créer classe `BriefingGenerator`
- Template-based (pas de LLM externe pour MVP)
- Sections:
  - "Bonjour, voici votre briefing musical du [DATE]"
  - "Titres Chauds" (top 5 du jour)
  - "À Surveiller" (artistes émergents)
  - "En Résumé"

**Exit Criteria**:
- `python -c "from src.briefing_gen import BriefingGenerator; g = BriefingGenerator(); print(g.generate(data))"` retourne un script

#### Tâche 2.2: Script to Text conversion
- Format Markdown pour lisibilité
- Sauvegarde `briefings/YYYY-MM-DD_briefing.txt`
- Francais correct, phrases raccourcies pour oral

**Exit Criteria**:
- Script généré est fluide quand lu à voix haute

#### Tâche 2.3: Duration estimation
- Calculate estimated audio duration from word count
- Target: 3-5 minutes max
- Cut/summarize si trop long

**Exit Criteria**:
- Duration estimation ± 30 secondes vs final audio

**Audit Point 2**: Est-ce que le script généré sonne naturel? Est-ce que Cey l'approuverait?

---

## 5. Phase 3: TTS Integration

### Objectif
Synthèse vocale du script en fichier audio.

### Tâches

#### Tâche 3.1: Copy from LunaPod
- Copier `tts.py` depuis LunaPod
- Conserver MiniMax integration
- Conserver `_mock_synthesize()` pour dev mode

**Exit Criteria**:
- `python -c "from src.tts import TTSEngine; t = TTSEngine()"` fonctionne

#### Tâche 3.2: ElevenLabs fallback (optional)
- Skip pour MVP
- Prévoir interface si qualité MiniMax insuffisante

**Exit Criteria**: N/A (skip)

#### Tâche 3.3: Voice quality tuning
- Adapter voice_id pour voix féminine FR
- Ajuster speed (parlé ~140 words/min)
- Sample rate: 44100 (podcast quality)

**Exit Criteria**:
- Audio généré: voix féminine claire, compréhensible

**Audit Point 3**: Qualité vocale acceptable? Mock mode fonctionne?

---

## 6. Phase 4: Music Background

### Objectif
Ajouter musique de fond au briefing.

### Tâches

#### Tâche 4.1: Background Music Selection (music_source.py)
- Phase 1: Utiliser Pixabay CC0 pre-selection
- Stocker 3-5 fichiers ambient dans `resources/music/`
- Sélection aléatoire ou round-robin

**Exit Criteria**:
- `ls resources/music/` contient au moins 3 fichiers MP3

#### Tâche 4.2: Music Integration
- Passer music_file au mixer
- Volume: 0.2-0.3 (voix reste dominante)
- Fade-in/out si possible

**Exit Criteria**:
- Briefing final a musique de fond audible mais subtile

#### Tâche 4.3: MiniMax Music (Phase 2 option)
- Skip pour MVP
- Check si quality acceptable avant adoption

**Exit Criteria**: N/A (skip)

**Audit Point 4**: Musique appropriée pour briefing? Volume balance OK?

---

## 7. Phase 5: Mix FFmpeg

### Objectif
Mixer voix + musique en fichier MP3 final.

### Tâches

#### Tâche 5.1: Copy from LunaPod
- Copier `mixer.py` depuis LunaPod
- Conserver FFmpeg subprocess integration
- Conserver error handling

**Exit Criteria**:
- `python -c "from src.mixer import AudioMixer; m = AudioMixer()"` fonctionne

#### Tâche 5.2: Output Format
- MP3 128kbps (podcast standard)
- Normalisation loudness (target -16 LUFS)
- Mono output (suffisant pour voix parlée)

**Exit Criteria**:
- Fichier output playable dans n'importe quel lecteur MP3

#### Tâche 5.3: File naming + organization
- Format: `briefings/YYYY-MM-DD_briefing.mp3`
- Créer répertoire `briefings/` si nécessaire
- Cleanup temp files après mix

**Exit Criteria**:
- `lunabrief run` génère le fichier avec bon format

**Audit Point 5**: Fichier MP3 final playable? Qualité audio OK?

---

## 8. Phase 6: CLI + Polish

### Objectif
Interface CLI complète et user-friendly.

### Tâches

#### Tâche 6.1: CLI Structure (cli.py)
Commands:
- `lunabrief run` — Génère briefing du jour
- `lunabrief preview` — Affiche script sans générer audio
- `lunabrief config` — Affiche/modifie configuration
- `lunabrief --help` — Aide

Options:
- `--topic` — Sujet spécifique (optionnel)
- `--output` — Dossier de sortie (optionnel)
- `--mock` — Mode développement (optionnel)

**Exit Criteria**:
- `lunabrief --help` affiche toutes les commandes

#### Tâche 6.2: Rich UI
- Header stylé "🎵 LunaBrief"
- Progress bars pour chaque étape
- Couleurs: cyan pour steps, green pour success, red pour errors
- Panel résumé à la fin

**Exit Criteria**:
- Output CLI est lisible et stylé (comme LunaPod)

#### Tâche 6.3: Error Handling
- Validation config au démarrage
- Messages d'erreur clairs
- Exit codes appropriés (1 = error, 0 = success)

**Exit Criteria**:
- Pas de traceback incompréhensible pour l'utilisateur

#### Tâche 6.4: README + Documentation
- Installation instructions
- Configuration guide
- Usage examples
- Troubleshooting

**Exit Criteria**:
- Cey peut installer et utiliser LunaBrief sans poser de questions

**Audit Point 6**: CLI est-il intuitif? Est-ce que Cey peut lancer `lunabrief run` sans documentation?

---

## 9. Phase 7: Tests + Documentation

### Objectif
Validation complète + documentation finale.

### Tâches

#### Tâche 7.1: Unit Tests
- `test_config.py` — Test loading config
- `test_scraper.py` — Test scraping (mock response)
- `test_briefing_gen.py` — Test script generation
- `test_mixer.py` — Test audio mixing

**Exit Criteria**:
- `pytest` passe avec >80% coverage sur core modules

#### Tâche 7.2: Integration Tests
- `test_integration.py` — End-to-end test
- Mock toutes les APIs externes
- Vérifie que run complet fonctionne

**Exit Criteria**:
- `pytest tests/test_integration.py` passe

#### Tâche 7.3: Manual Validation
- Run LunaBrief avec Cey (vrai environnement)
- Vérifier qualité audio
- Ajuster selon feedback

**Exit Criteria**:
- Cey approuve le output

#### Tâche 7.4: Documentation Finale
- Update README.md
- Ajouter troubleshooting section
- Ajouter examples d'usage

**Exit Criteria**:
- Documentation complète et vérifiée

---

## 10. Task Breakdown Summary

```
Phase 0 (Setup)
├── 0.1: Structure projet
├── 0.2: Config (adapt from LunaPod)
├── 0.3: Dependencies setup
└── 0.4: Git init

Phase 1 (Scraping)
├── 1.1: Spotify source
├── 1.2: RSS source (SKIP MVP)
├── 1.3: Scraper adapted
└── 1.4: Source aggregation

Phase 2 (Script)
├── 2.1: BriefingGenerator
├── 2.2: Text conversion
└── 2.3: Duration estimation

Phase 3 (TTS)
├── 3.1: Copy tts.py
├── 3.2: ElevenLabs fallback (SKIP MVP)
└── 3.3: Voice tuning

Phase 4 (Music)
├── 4.1: Music selection
├── 4.2: Music integration
└── 4.3: MiniMax music (SKIP MVP)

Phase 5 (Mix)
├── 5.1: Copy mixer.py
├── 5.2: Output format
└── 5.3: File naming

Phase 6 (CLI)
├── 6.1: CLI structure
├── 6.2: Rich UI
├── 6.3: Error handling
└── 6.4: README

Phase 7 (Tests)
├── 7.1: Unit tests
├── 7.2: Integration tests
├── 7.3: Manual validation
└── 7.4: Doc finale
```

---

## 11. Audit Points Schedule

| Audit | Timing | Criteria | Who |
|-------|--------|----------|-----|
| AP1 | End Phase 1 | Spotify scraping works, cache ok | Self-check |
| AP2 | End Phase 2 | Script sounds natural | Review with Cey |
| AP3 | End Phase 3 | TTS quality acceptable | Self-check |
| AP4 | End Phase 4 | Music volume balanced | Review with Cey |
| AP5 | End Phase 5 | MP3 playable, quality ok | Self-check |
| AP6 | End Phase 6 | CLI intuitive | Review with Cey |
| AP7 | End Phase 7 | All tests pass, docs complete | Final |

---

## 12. Dependency Matrix

```
scraper.py ──────────────→ briefing_gen.py
                               │
spotify_source.py ──────────────│
                               ▼
                          tts.py → mixer.py → output.mp3
                               ▲
                               │
                    music_source.py
```

**Note**:顺序 est strict:
- Phase 1 doit être complet avant Phase 2
- Phase 2 doit être complet avant Phase 3
- etc.

---

## 13. Risk Mitigation Steps

| Risk | Mitigation | Trigger |
|------|------------|---------|
| Spotify rate limit | Cache 6h TTL, batch requests | AP1 check |
| TTS API down | Mock mode, text fallback | AP3 check |
| Music quality bad | Pre-selected CC0 files | AP4 check |
| FFmpeg not found | Validate in config.py | AP5 check |

---

*Plan de travail — à suivre méthodiquement, phase par phase*