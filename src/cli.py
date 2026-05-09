"""
cli.py — Interface CLI pour LunaBrief

Point d'entrée principal avec Rich pour le formatting.
Commandes: run, preview, config, help

par Luna pour Luna 🎵
"""

import sys
import asyncio
from pathlib import Path
from typing import Optional
from datetime import date

import click
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

# Use relative imports for package context
from .config import load_config, get_config, validate_config
from .briefing_gen import BriefingGenerator
from .spotify_source import SpotifySource
from .tts import TTSEngine
from .mixer import AudioMixer
from .music_source import MusicSource


console = Console()


def print_header():
    """Affiche le header stylé LunaBrief."""
    console.print(Panel.fit(
        "[bold magenta]🎵 LunaBrief[/bold magenta] — Briefing Musical Quotidien\n"
        "[dim]by Luna pour Luna[/dim]",
        border_style="cyan"
    ))


def print_step(step: str, message: str):
    """Affiche une étape du process."""
    console.print(f"\n[bold cyan]➜ {step}[/bold cyan] {message}")


def print_success(message: str):
    """Affiche un message de succès."""
    console.print(f"[bold green]✓[/bold green] {message}")


def print_error(message: str):
    """Affiche un message d'erreur."""
    console.print(f"[bold red]✗[/bold red] {message}")


# === Commandes CLI ===

@click.group()
@click.version_option(version="0.1.0")
def main():
    """🎵 LunaBrief — Génère ton briefing musical du jour en 3 minutes."""
    pass


@main.command()
@click.option("--mock", is_flag=True, help="Mode développement (pas d'API réelle)")
@click.option("--output", "-o", type=click.Path(), help="Dossier de sortie")
def run(mock: bool, output: Optional[str]):
    """
    Génère le briefing musical du jour.
    
    Exemples:
    
    • Briefing complet:
        lunabrief run
    
    • Mode dev (mock):
        lunabrief run --mock
    """
    print_header()
    
    config = get_config()
    
    # Override mock mode
    if mock:
        config.mock_mode = True
    
    # Output dir
    output_dir = Path(output) if output else config.briefings_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Validate config
    errors = validate_config(config)
    if errors:
        console.print("[yellow]⚠️ Configuration warnings:[/yellow]")
        for err in errors:
            console.print(f"  • {err}")
        console.print()
    
    console.print(f"[bold]Mode:[/bold] {'Mock' if config.mock_mode else 'Production'}")
    console.print(f"[bold]Date:[/bold] {date.today()}")
    
    try:
        # === Étape 1 : Scraping Spotify ===
        print_step("Spotify", "Récupération du Top 50...")
        
        spotify = SpotifySource()
        try:
            charts = spotify.get_top_50()
            print_success(f"{len(charts)} titres récupérés du Top 50")
        finally:
            spotify.close()
        
        # === Étape 2 : Script Generation ===
        print_step("Script", "Génération du briefing...")
        
        generator = BriefingGenerator()
        script = generator.generate(charts)
        print_success(f"Script généré (~{script.get('estimated_duration', '?')} min)")
        
        # Sauvegarde le script
        script_path = output_dir / f"{date.today()}_briefing.txt"
        script_path.write_text(script.get("text", ""), encoding='utf-8')
        print_success(f"Script sauvegardé: {script_path.name}")
        
        if config.mock_mode:
            console.print("\n[yellow]⚠️ Mode mock — audio non généré[/yellow]")
            console.print("\n" + "=" * 50)
            console.print(Panel.fit(
                "[bold green]✓ Briefing prêt ![/bold green]\n\n"
                f"📄 Script: {script_path.name}\n"
                f"🎵 Titres: {len(charts)}",
                border_style="green"
            ))
            return
        
        # === Étape 3 : TTS ===
        print_step("TTS", "Synthèse vocale...")
        
        tts_engine = TTSEngine()
        try:
            voice_segments = asyncio.run(tts_engine.synthesize(
                script.get("text", ""),
                output_dir / "tts"
            ))
            print_success(f"{len(voice_segments)} segments générés")
        finally:
            asyncio.run(tts_engine.close())
        
        if not voice_segments:
            print_error("Échec de la synthèse vocale")
            sys.exit(1)
        
        # === Étape 4 : Music ===
        print_step("Music", "Sélection de la musique de fond...")
        
        music_source = MusicSource()
        music_file = music_source.get_random_background()
        if music_file:
            print_success(f"Musique: {music_file.name}")
        else:
            console.print("[yellow]⚠️ Pas de musique de fond disponible[/yellow]")
        
        # === Étape 5 : Mix ===
        print_step("Mix", "Mixage audio final...")
        
        mixer = AudioMixer()
        voice_files = [seg["file_path"] for seg in voice_segments]
        output_file = output_dir / f"{date.today()}_briefing.mp3"
        
        try:
            mixer.mix(
                voice_files=voice_files,
                music_file=music_file,
                output_path=output_file
            )
            print_success(f"Briefing généré: {output_file.name}")
        except Exception as e:
            print_error(f"Mix échoué: {e}")
            sys.exit(1)
        
        # === Résumé ===
        console.print("\n" + "=" * 50)
        console.print(Panel.fit(
            f"[bold green]✓ Briefing prêt ![/bold green]\n\n"
            f"📄 Script: {script_path.name}\n"
            f"🎙️ Audio: {output_file.name}",
            border_style="green"
        ))
        
    except KeyboardInterrupt:
        console.print("\n[yellow]⚠️ Opération annulée[/yellow]")
        sys.exit(130)
    except Exception as e:
        console.print(f"\n[bold red]✗ Erreur:[/bold red] {e}")
        sys.exit(1)


@main.command()
def preview():
    """Affiche le script du briefing du jour (sans générer l'audio)."""
    print_header()
    
    config = get_config()
    today = date.today()
    script_path = config.briefings_dir / f"{today}_briefing.txt"
    
    if not script_path.exists():
        print_error(f"Pas de briefing pour aujourd'hui ({today})")
        console.print("\nLance 'lunabrief run' pour générer le briefing du jour.")
        sys.exit(1)
    
    content = script_path.read_text(encoding='utf-8')
    
    console.print(f"\n[bold]Briefing du {today}[/bold]\n")
    console.print(Panel(
        content,
        title="Script",
        border_style="cyan"
    ))


@main.command()
def config():
    """Affiche la configuration actuelle."""
    print_header()
    
    config = get_config()
    
    console.print("\n[bold]Configuration LunaBrief[/bold]\n")
    
    console.print(f"[cyan]Output:[/cyan] {config.output_dir}")
    console.print(f"[cyan]Cache:[/cyan] {config.cache_dir}")
    console.print(f"[cyan]Briefings:[/cyan] {config.briefings_dir}")
    console.print(f"[cyan]Resources:[/cyan] {config.resources_dir}")
    console.print(f"[cyan]FFmpeg:[/cyan] {config.ffmpeg_path}")
    console.print(f"[cyan]Mock:[/cyan] {config.mock_mode}")
    console.print(f"[cyan]Spotify:[/cyan] {'✓ Configuré' if config.spotify_client_id else '✗ Non configuré'}")
    console.print(f"[cyan]MiniMax:[/cyan] {'✓ Configuré' if config.minimax_api_key else '✗ Non configuré'}")


@main.command()
@click.argument("topic")
def scrape(topic: str):
    """Test le scraping Spotify avec un topic."""
    print_header()
    
    print_step("Spotify", f"Recherche: '{topic}'...")
    
    spotify = SpotifySource()
    try:
        results = spotify.search_tracks(topic, limit=10)
        
        if not results:
            print_error("Aucun résultat")
            sys.exit(1)
        
        print_success(f"{len(results)} titres trouvés")
        
        console.print("\n[bold]Résultats:[/bold]")
        for i, track in enumerate(results, 1):
            console.print(f"  [cyan]{i}.[/cyan] {track['title']} — {track['artist']}")
        
    finally:
        spotify.close()


# === Entry point ===

if __name__ == "__main__":
    main()