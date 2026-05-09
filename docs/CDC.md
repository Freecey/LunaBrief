# LunaBrief — Cahier des Charges (CDC)

## 1. Concept & Vision

**LunaBrief** est un générateur quotidien de briefing musical IA. Chaque matin (ou à la demande), l'outil scrape l'actualité musicale depuis sources multiples, génère un résumé contextuel via LLM, le convertit en audio parlé avec TTS, et mix le tout avec une musique de fond pour produire un fichier audio prêt à diffuser — podcast brief, newsletter vocale, ou contenu pour réseaux sociaux.

**Vision**: Devenir le "daily digest" audio indispensable pour les professionnels de la musique — artistes, labels, marketers — qui veulent rester informés sans y passer 30 minutes par jour.

**Personnalité**: LUNA, une voix IA féminine, chaleureuse mais professionnelle, qui délivre l'information comme une présentatrice radio expérimentée. Elle ne lit pas des données brutes — elle raconte l'actualité.

---

## 2. Utilisateurs Cibles

### Primary: Cey (Cedric AUDRIT)
- Distributions de musique AI sur YouTube et Spotify
- Besoin: Rester informé sur les tendances, nouveaux titres chauds, changements de charts
- Contexte: Pas le temps de scraper manuellement, consommation en mobilité (vélo, sport)
- Format préféré: Audio court (3-5 min), consommable pendant le sport/transport

### Secondary: Professionnels de la musique
- Labels indépendants cherchant à monitorer les charts
- Marketers musicaux cherchant les tendances de la semaine
- Journalistes musicaaux ayant besoin d'un résumé matinal

### User Stories
```
En tant que Cey, je veux ouvir un briefing de 4 minutes chaque matin 
qui me dit quels sont les 5 titres qui montent, les news importantes, 
et les opportunités à saisir — sans toucher mon clavier.
```

---

## 3. Features Core vs Nice-to-Have

### Core Features (MVP)
1. **Scraping automatique** de sources музыкальной информации
   - Spotify Daily Top 50 (charts)
   - Billboard RSS (若有)
   - MusicTech news
   - Au moins 2 sources opérationnelles

2. **Génération de script LLM**
   - Résumé structuré: "Titres chauds", "Nouvelles", "À surveiller"
   - Format podcast hablable
   - 3-5 minutes de contenu

3. **Synthèse vocale TTS**
   - Voix féminine chaude (Luna)
   - fichiers WAV/MP3

4. **Mix audio**
   - Voix + musique de fond
   - Volume équilibrée
   - Output: fichier MP3 final

5. **CLI simple**
   - `lunabrief run` → génère le briefing du jour
   - `lunabrief preview` → affiche le script sans audio
   - `lunabrief config` → configure les API keys

### Nice-to-Have (Phase 2+)
- Programmation quotidienne (cron)
- Mode " breaking news" pour événements majeurs
- Intégration notification (Discord, email)
- Interface web dashboard
- Support multilingue (EN/FR)
- Personnalisation du briefing (artiste spécifique suivi)

---

## 4. Contraintes & Limitations

### Budget API
- **Spotify API**: Gratuit avec limitation (500 req/hour via Client Credentials)
- **MiniMax TTS**: Coût ~$0.015/minute (模型speech-01)
- **Billboard RSS**: Gratuit mais limité (parse only)
- **MusicTech**: Scraping gratuit mais instable

### Limitations techniques
- **FFmpeg**: Doit être installé sur le système (pas de library Python)
- **Storage**: Les fichiers temporaires doivent être nettoyés
- **Latence**: Script generation LLM peut prendre 10-30 secondes
- **Sources**: Certaines pages peuvent être inaccessibles (rate limiting, anti-scraping)

### Contraintes de qualité audio
- Voix doit être compréhensible sur haut-parleur de vélo
- Musique de fond subtile, pas distractrice
- Durée cible: 3-5 minutes (pas plus de 8)

---

## 5. Risques Identifiés

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| Spotify API rate limit | Medium | High | Cache local, fallback vers données mock |
| TTS API down | Low | High | Mode fallback avec fichier pré-généré |
| Source web inacessible | Medium | Medium | Multi-sources, graceful degradation |
| LLM génère contenu inadéquat | Low | Medium | Prompt engineering, validation du output |
| Musique générée de mauvaise qualité | Medium | Medium | Évaluation humaine, fallback vers musique libre |

---

## 6. Use Cases Prioritaires

### UC1: Briefing matinal automatique
```
Cey lance "lunabrief run" → 
Sistema scrape 3 sources → 
Génère script 4 min → 
Synthétise voix Luna → 
Mix avec ambient music → 
Output: ~/briefings/YYYY-MM-DD_briefing.mp3
```

### UC2: Briefing sur demande (breaking news)
```
Cey lance "lunabrief run --topic Taylor Swift new release" →
Sistema scrape sources spécifiques →
Génère briefing contextuel →
Mix audio →
Output immédiat
```

### UC3: Preview avant génération
```
Cey lance "lunabrief preview" →
Sistema affiche le script généré →
Cey peut ajuster ou accepter →
Generation audio si validé
```

---

## 7. Hypothèses

1. Cey a accès à une machine avec FFmpeg installé
2. Cey possède des API keys MiniMax (pour TTS)
3. Cey a un compte Spotify Developer (pour charts)
4. Le briefing sera consommé sur mobile (haut-parleur ou casque)

---

## 8. Out of Scope (pour le MVP)

- Interface web / dashboard
- Stockage en base de données
- Distribution automatique (upload to Spotify/YouTube)
- Analyse de concurrence
- Recommendations personnalisées via ML
- Mobile app
- Intégration sociale media posting