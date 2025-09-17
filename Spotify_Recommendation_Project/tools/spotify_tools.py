from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field
from services.spotify_service import SpotifyService

class SpotifyRecommendationInput(BaseModel):
    """Input schema for Spotify recommendations."""
    genres: list = Field(..., description="List of VALID Spotify music genres")
    audio_features: dict = Field(..., description="Audio feature preferences")
    limit: int = Field(default=50, description="Number of recommendations")

class SpotifyRecommendationTool(BaseTool):
    name: str = "Spotify Recommendation Tool"
    description: str = ("Get music recommendations from Spotify based on genres and audio features. "
                        "Use only valid Spotify genres: pop, rock, indie, electronic, hip-hop, jazz, classical, country, soul, latin, blues, reggae, funk, alternative, metal, folk, world-music")
    args_schema: Type[BaseModel] = SpotifyRecommendationInput

    def _run(self, genres: list, audio_features: dict, limit: int = 50) -> list:
        """Execute Spotify recommendation search with validation"""
        try:

            valid_genres = self._validate_spotify_genres(genres)
            

            validated_features = self._validate_audio_features(audio_features)
            
            spotify_service = SpotifyService()
            tracks = spotify_service.get_recommendations(valid_genres, validated_features, limit)
            
            if not tracks:
                print(f"⚠️ No recommendations found for genres: {valid_genres}")

                broader_features = {
                    'valence': min(max(validated_features.get('valence', 0.5), 0.3), 0.7),
                    'energy': min(max(validated_features.get('energy', 0.5), 0.3), 0.7)
                }
                tracks = spotify_service.get_recommendations(['pop', 'indie'], broader_features, limit)
            
            return tracks
            
        except Exception as e:
            print(f"❌ Spotify recommendation error: {e}")
            return []

    def _validate_spotify_genres(self, genres):
        """Ensure genres are valid for Spotify API"""
        valid_spotify_genres = [
            'pop', 'rock', 'indie', 'electronic', 'hip-hop', 'jazz', 'classical', 
            'country', 'soul', 'latin', 'blues', 'reggae', 'funk', 'alternative', 
            'metal', 'folk', 'world-music', 'house', 'techno', 'disco', 'gospel', 
            'punk', 'ambient', 'acoustic', 'dance', 'groove'
        ]
        

        genre_mapping = {
            'r-n-b': 'soul',
            'r&b': 'soul',
            'rnb': 'soul',
            'bollywood': 'world-music',
            'indian': 'world-music',
            'filmi': 'world-music',
            'hindi': 'world-music',
            'melancholic': 'alternative'
        }
        
        validated_genres = []
        for genre in genres:
            genre_clean = genre.lower().strip()
            
            if genre_clean in valid_spotify_genres:
                validated_genres.append(genre_clean)
            elif genre_clean in genre_mapping:
                validated_genres.append(genre_mapping[genre_clean])
        

        if not validated_genres:
            validated_genres = ['pop', 'indie', 'alternative']
        
        return validated_genres[:5]  

    def _validate_audio_features(self, audio_features):
        """Ensure audio features are properly formatted"""
        validated = {}
        

        feature_defaults = {
            'valence': 0.5,
            'energy': 0.5,
            'danceability': 0.5,
            'acousticness': 0.5
        }
        
        for feature, default in feature_defaults.items():
            value = audio_features.get(feature, default)

            validated[feature] = max(0.0, min(1.0, float(value)))
        
        return validated

class SpotifySearchInput(BaseModel):
    """Input schema for Spotify search."""
    mood_query: str = Field(..., description="Mood-based search query")
    limit: int = Field(default=20, description="Number of search results")

class SpotifySearchTool(BaseTool):
    name: str = "Spotify Search Tool"
    description: str = ("Search for tracks using mood-based query terms.")
    args_schema: Type[BaseModel] = SpotifySearchInput

    def _run(self, mood_query: str, limit: int = 20) -> list:
        """Execute mood-based track search"""
        try:
            spotify_service = SpotifyService()
            tracks = spotify_service.search_tracks(mood_query, limit)
            
            if not tracks:

                broader_queries = ['popular songs', 'top hits', 'music']
                for query in broader_queries:
                    tracks = spotify_service.search_tracks(query, limit)
                    if tracks:
                        break
            
            return tracks
        except Exception as e:
            print(f"❌ Spotify search error: {e}")
            return []


get_spotify_recommendations = SpotifyRecommendationTool()
search_tracks_by_mood = SpotifySearchTool()
