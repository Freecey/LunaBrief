# LunaBrief — Remise en Question (Challenges)

## 1. Critique du CDC Initial

### 1.1 Sur-Engineering?

Le CDC original propose 2 sources scraping minimum, mais est-ce vraiment nécessaire pour un MVP?

**Question**: Pourquoi ne pas commencer avec SEULEMENT Spotify API (charts) qui donne déjà:
- Daily Top 50 (playlist)
- Audio features
- Artist info

**Argument contre le sur-engineering**:
- Plus de sources = plus de points de failure
- 1 source robuste > 3 sources fragiles
- Temps de dev multiplié par nombre de sources

**Recommendation Challenger**:
- Phase 1: Spotify ONLY (charts via playlists)
- Phase 2: Ajouter Billboard RSS uniquement si vraiment nécessaire
- Phase 3: MusicTech scraping seulement si valeur ajoute prouvée

### 1.2 TTS Multi-Provider?

Le CDC mentionne MiniMax + ElevenLabs fallback, mais est-ce justifié?

**Réalité**:
- MiniMax fonctionne correctement pour l'usage
- ElevenLabs coûte 20x plus cher (non justifié pour un "daily brief")
- Complexité additionnelle pour切换 provider

**Recommendation Challenger**:
- Phase 1: MiniMax ONLY (mode mock si unavailable)
- Phase 2: ElevenLabs seulement si qualité MiniMax jugée insuffisante
- Ne pas implémenter le fallback "juste au cas où"

---

## 2. Features Oubliées / Sous-estimées

### 2.1 Gestion du Cache

**Oubli critique**: Pas de mention de caching des données scrapées.

**Problème**: 
- Si `lunabrief run` lancé 2 fois/jour, on refait les mêmes appels API
- Spotify rate limit peut être atteint rapidement
- Pas de "hier c'était quoi les tops" pour comparaison

**Recommendation**:
- Implémenter cache local (JSON files dans `~/.lunabrief/cache/`)
- TTL cache: 6h pour charts, 24h pour news
- Commande `lunabrief cache --clear` pour reset

### 2.2 Transcript Textuel

**Oubli**: Le CDC ne mentionne pas la sauvegarde du script en texte.

**Valeur ajoutée**:
- Cey peut lire le briefing au lieu de l'écouter
- Partage facile (copy/paste)
- Archivage pour référence

**Recommendation**:
- Toujours sauvegarder `YYYY-MM-DD_briefing.txt` alongside `YYYY-MM-DD_briefing.mp3`
- Format: Markdown pour lisibilité

### 2.3 Configuration des Sources

**Oubli**: Pas de moyen de configurer quelles sources utiliser.

**Scénario**: Cey veut juste les charts Spotify, pas de MusicTech (trop bruit).

**Recommendation**:
- Ajouter flag `--sources spotify,billboard` ou config YAML
- Par défaut: toutes les sources (mode "full")

### 2.4 Date/Heure du Briefing

**Sous-estimé**: Le format de date dans le nom du fichier est critique.

**Problème potentiel**:
- `briefing.mp3` → overwrite chaque jour
- `2024-05-09_briefing.mp3` → mieux, mais peut créer trop de fichiers

**Recommendation**:
- Format: `briefings/YYYY-MM-DD_briefing.mp3`
- Éventuellement: `briefings/YYYY/YYYY-MM-DD_briefing.mp3` (par année)
- Commande `lunabrief latest` pour trouver le plus récent

---

## 3. Risques Coûteux à Réduire

### 3.1 Rate Limit Spotify

**Risque**: 500 req/hour c'est peu si on scrape plusieurs playlists.

**Scénario catastrophe**:
- `lunabrief run` → 10 req Spotify
- Si lancé 10 fois → rate limit atteint
- Perte de données, briefing incomplet

**Mitigation recommandée**:
- Cache agressif (TTL 6h minimum)
- Batch les requests (1 playlist = 1 request, pas 50)
- Logging des requests pour monitorer

### 3.2 TTS API Failure

**Risque**: MiniMax down = pas de briefing.

**Scénario**: Cey lance `lunabrief run` le matin, API down, il n'a pas son briefing.

**Mitigation recommandée**:
- Mode "text-only" si TTS fail (génère quand même le .txt)
- Notification "TTS unavailable, briefing text only"
- Queue le retry pour plus tard (optionnel)

### 3.3 Music Generation Instable

**Risque**: MiniMax music-2.6 pas assez bon pour podcast.

**Réalité**: AI music generation est encore jeune, qualité variable.

**Mitigation recommandée**:
- Ne PAS mettre music-2.6 comme unique option
- Fallback: silence (voix seule) ou musique CC0 pré-téléchargée
- Phase 2 seulement: demander confirmation humaine si quality OK

---

## 4. Complexité Inutile Identifiée

### 4.1 Script Generation LLM Complexe

**Sur-ingénierie**: Le CDC mentionne "LLM génère un résumé contextuel" comme si on avait besoin de GPT-4.

**Réalité**:
- Un template simple avec les données structurées suffit amplement
- "Titres Chauds: 1. Titre - Artist (position)" ne nécessite pas un LLM
- Un prompt type vers MiniMax avec les données suffit

**Recommendation**:
- Phase 1: Templates basés sur les données scrapées (pas de LLM externe)
- Phase 2: MiniMax LLM call UNIQUEMENT si templates insufficient
- Garder simple: les données sont déjà structurées

### 4.2 Multi-format Output

**Sur-ingénierie**: Le CDC mentionne MP3, WAV, etc.

**Réalité**: 
- Podcast standard = MP3 128kbps
- Pourquoi supporter WAV? (fichiers 10x plus gros)
- Si qualité needed: AAC 256kbps au lieu de WAV

**Recommendation**:
- MP3 only pour MVP (128kbps)
- Si besoin qualité: AAC 256kbps optionnel

### 4.3 "Interactive Mode"

**Sur-ingénierie**: Le CDC mentionne un mode interactif复杂.

**Réalité**:
- Cey veut lancer "lunabrief run" et recevoir son fichier
- Pas besoin de mode interactif pour un daily tool
- CLI simple avec flags suffit

**Recommendation**:
- Supprimer interactive mode du MVP
- Commandes: `run`, `preview`, `config`, `help` uniquement

---

## 5. Priorisation MVP vs Nice-to-Have

### MVP (Phase 1) — doit être implémenté

| Feature | Justification |
|---------|----------------|
| Spotify charts scraping | Core value: quoi de neuf dans les charts |
| Script generation (template-based) | Briefing structuré |
| TTS MiniMax | Voix du briefing |
| Mix avec music (simple) | Production value |
| CLI `run` + `preview` | Interface utilisateur |
| Cache local | Éviter rate limits |
| Transcript textuel | Fallback + partage |

### Phase 2 (Nice-to-have, après MVP validé)

| Feature | Justification |
|---------|----------------|
| Billboard RSS | Complément charts |
| ElevenLabs fallback TTS | Qualité si MiniMax fail |
| Command `latest` | Trouver dernier briefing |
| Config file YAML | Persistance settings |

### Phase 3 (Future, si besoin réel)

| Feature | Justification |
|---------|----------------|
| MusicTech scraping | News profondeur |
| LLM script enhancement | Resumé plus narratif |
| Scheduling (cron) | Automatisation |
| Multi-voix | Personnalisation |

---

## 6. Questions Ouvertes

### Q1: Format audio final?
**Option A**: MP3 128kbps (standard podcast)  
**Option B**: AAC 256kbps (meilleure qualité)  
**Recommandation**: MP3 128kbps (compatibilité > qualité pour briefing quotidien)

### Q2: Durée cible du briefing?
**Option A**: 3-5 min (court, efficient)  
**Option B**: 5-10 min (détaillé)  
**Recommandation**: 3-5 min (Cey le consomme pendant le sport, format court preferable)

### Q3: Musique de fond ou pas?
**Option A**: Avec musique (ambiance)  
**Option B**: Voix seule (plus clair)  
**Recommandation**: Avec musique légère, volume bas (0.2-0.3 ratio voix:musique)

### Q4: Génération music AI ou library?
**Option A**: MiniMax music-2.6 (AI generation)  
**Option B**: Pixabay CC0 pre-selection  
**Recommandation**: Phase 1 = Pixabay CC0 (fiable, gratuit). Phase 2 = MiniMax music si quality OK.

---

## 7. Recommandations Finales

### Arrêter le sur-engineering
- 1 source (Spotify) > 3 sources fragiles
- Template > LLM pour Phase 1
- MP3 128kbps > multi-format
- CLI simple > interactive mode

### Focus sur le core value
- Cey veut savoir: "Quels sont les titres qui marchent?"
- Réponse: Scrap Spotify charts → Template script → TTS → Mix → File
- Tout le reste est nice-to-have

### Validation before complexity
- MVP avec Spotify ONLY
- Si ça marche et que Cey demande plus → ajouter sources
- Pas de speculation sur besoins futurs

---

*Document de travail — à discuter avec Cey avant implémentation*