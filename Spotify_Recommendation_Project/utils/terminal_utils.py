
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.progress import Progress, SpinnerColumn, TextColumn
import time
from typing import Dict, List, Any

console = Console()

class TerminalFormatter:
    @staticmethod
    def print_header():
        """Print application header"""
        header_text = """
ðŸŽµ AI Music Recommendation System ðŸŽµ
GPT-4 Mood Analysis + CrewAI Multi-Agent + Spotify Integration
        """
        console.print(Panel(header_text, style="bold blue", expand=False))
    
    @staticmethod
    def print_mood_analysis(mood_analysis: Dict[str, Any]):
        """Display mood analysis results"""
        console.print("\nðŸ§  [bold green]Mood Analysis Results[/bold green]")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Aspect", style="cyan")
        table.add_column("Value", style="green")
        
        table.add_row("Primary Mood", mood_analysis.get('primary_mood', 'Unknown').title())
        table.add_row("Energy Level", f"{mood_analysis.get('energy_level', 5)}/10")
        table.add_row("Recommended Genres", ", ".join(mood_analysis.get('recommended_genres', [])))
        table.add_row("Explanation", mood_analysis.get('mood_explanation', 'N/A'))
        
        console.print(table)
    
    @staticmethod
    def print_playlist_metadata(metadata: Dict[str, Any]):
        """Display playlist metadata"""
        console.print(f"\nðŸŽµ [bold green]{metadata['title']}[/bold green]")
        console.print(f"ðŸ“ {metadata['description']}")
        console.print(f"â±ï¸  Duration: {metadata['duration_minutes']} minutes")
        console.print(f"ðŸŽ¤ Artists: {metadata['unique_artists']} unique artists")
        console.print(f"ðŸ“Š Average Popularity: {metadata['average_popularity']}/100")
    
    @staticmethod
    def print_track_list(tracks: List[Dict[str, Any]], show_details: bool = False):
        """Display track list in a formatted table"""
        console.print("\nðŸŽ¼ [bold green]Your Personalized Playlist[/bold green]")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("#", justify="center", width=3)
        table.add_column("Track", style="cyan")
        table.add_column("Artist", style="green")
        table.add_column("Popularity", justify="center", width=10)
        
        if show_details:
            table.add_column("Mood Score", justify="center", width=10)
            table.add_column("Energy", justify="center", width=8)
            table.add_column("Valence", justify="center", width=8)
        
        for i, track in enumerate(tracks, 1):
            duration_ms = track.get('duration_ms', 0)
            duration_min = f"{duration_ms // 60000}:{(duration_ms % 60000) // 1000:02d}"
            
            row = [
                str(i),
                f"{track.get('name', 'Unknown')} ({duration_min})",
                track.get('artist', 'Unknown'),
                f"{track.get('popularity', 0)}/100"
            ]
            
            if show_details:
                row.extend([
                    f"{track.get('mood_compatibility', 0):.2f}",
                    f"{track.get('energy', 0):.2f}",
                    f"{track.get('valence', 0):.2f}"
                ])
            
            table.add_row(*row)
        
        console.print(table)
    
    @staticmethod
    def print_statistics(stats: Dict[str, Any]):
        """Display recommendation statistics"""
        console.print("\nðŸ“Š [bold green]Recommendation Statistics[/bold green]")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")
        
        table.add_row("Candidates Processed", str(stats.get('candidates_processed', 0)))
        table.add_row("Tracks After Filtering", str(stats.get('tracks_filtered', 0)))
        table.add_row("Final Track Count", str(stats.get('final_track_count', 0)))
        table.add_row("Avg Mood Compatibility", f"{stats.get('avg_mood_compatibility', 0):.3f}")
        table.add_row("Avg Diversity Score", f"{stats.get('avg_diversity_score', 0):.3f}")
        
        console.print(table)
    
    @staticmethod
    def print_spotify_links(tracks: List[Dict[str, Any]]):
        """Display Spotify links for tracks"""
        console.print("\nðŸ”— [bold green]Spotify Links[/bold green]")
        
        for i, track in enumerate(tracks[:10], 1):  # Show first 10
            spotify_url = track.get('spotify_url', 'N/A')
            console.print(f"{i:2d}. {track.get('name', 'Unknown')} - {spotify_url}")
        
        if len(tracks) > 10:
            console.print(f"... and {len(tracks) - 10} more tracks")
    
    @staticmethod
    def show_progress(description: str, duration: int = 3):
        """Show progress spinner"""
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task(description, total=None)
            time.sleep(duration)