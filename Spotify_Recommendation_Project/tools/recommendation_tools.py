from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field
from services.recommendation_service import RecommendationService

class TrackRankingInput(BaseModel):
    """Input schema for track ranking."""
    tracks: list = Field(..., description="List of tracks to rank")
    mood_analysis: dict = Field(..., description="Mood analysis data")

class TrackRankingTool(BaseTool):
    name: str = "Track Ranking Tool"
    description: str = ("Rank tracks by mood compatibility and other criteria")
    args_schema: Type[BaseModel] = TrackRankingInput

    def _run(self, tracks: list, mood_analysis: dict) -> list:
        """Rank tracks by relevance"""
        rec_service = RecommendationService()
        return rec_service.rank_tracks_by_multiple_criteria(tracks, mood_analysis)

class TrackFilteringInput(BaseModel):
    """Input schema for track filtering."""
    tracks: list = Field(..., description="List of tracks to filter")
    mood_analysis: dict = Field(..., description="Mood analysis data")

class TrackFilteringTool(BaseTool):
    name: str = "Track Filtering Tool"
    description: str = ("Filter tracks based on mood compatibility and quality criteria")
    args_schema: Type[BaseModel] = TrackFilteringInput

    def _run(self, tracks: list, mood_analysis: dict) -> list:
        """Filter tracks by criteria"""
        rec_service = RecommendationService()
        return rec_service.filter_tracks_by_criteria(tracks, mood_analysis)

class TrackArrangementInput(BaseModel):
    """Input schema for track arrangement."""
    tracks: list = Field(..., description="List of tracks to arrange")

class TrackArrangementTool(BaseTool):
    name: str = "Track Arrangement Tool" 
    description: str = ("Arrange tracks in optimal listening order")
    args_schema: Type[BaseModel] = TrackArrangementInput

    def _run(self, tracks: list) -> list:
        """Arrange tracks for optimal flow"""
        rec_service = RecommendationService()
        return rec_service.arrange_tracks_for_optimal_flow(tracks)

class PlaylistMetadataInput(BaseModel):
    """Input schema for playlist metadata."""
    mood_analysis: dict = Field(..., description="Mood analysis data")
    tracks: list = Field(..., description="List of tracks")

class PlaylistMetadataTool(BaseTool):
    name: str = "Playlist Metadata Tool"
    description: str = ("Generate playlist title, description and metadata")
    args_schema: Type[BaseModel] = PlaylistMetadataInput

    def _run(self, mood_analysis: dict, tracks: list) -> dict:
        """Create playlist metadata"""
        rec_service = RecommendationService()
        return rec_service.generate_playlist_metadata(mood_analysis, tracks)

# Create tool instances
rank_tracks_by_relevance = TrackRankingTool()
filter_tracks_by_criteria = TrackFilteringTool()
arrange_tracks_for_flow = TrackArrangementTool()
create_playlist_metadata = PlaylistMetadataTool()