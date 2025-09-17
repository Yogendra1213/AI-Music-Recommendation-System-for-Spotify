import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
from typing import List, Dict, Any
from config.settings import Config

class SpotifyService:
    def __init__(self):
        try:
            client_credentials_manager = SpotifyClientCredentials(
                client_id=Config.SPOTIFY_CLIENT_ID,
                client_secret=Config.SPOTIFY_CLIENT_SECRET
            )
            self.sp = spotipy.Spotify(client_credentials_manager=client_credentials_manager)
            print("âœ… Connected to Spotify API successfully!")
        except Exception as e:
            print(f"âŒ Failed to connect to Spotify API: {e}")
            raise
    
    def get_recommendations(self, genres: List[str], audio_features: Dict[str, float], limit: int = 50) -> List[Dict]:
        """Get recommendations based on genres and audio features"""
        try:

            seed_genres = genres[:5] if genres else ['pop']
            

            spotify_params = {}
            if 'valence' in audio_features:
                spotify_params['target_valence'] = audio_features['valence']
            if 'energy' in audio_features:
                spotify_params['target_energy'] = audio_features['energy']
            if 'danceability' in audio_features:
                spotify_params['target_danceability'] = audio_features['danceability']
            if 'acousticness' in audio_features:
                spotify_params['target_acousticness'] = audio_features['acousticness']
            
            recommendations = self.sp.recommendations(
                seed_genres=seed_genres,
                limit=limit,
                **spotify_params
            )
            

            formatted_tracks = []
            track_ids = [track['id'] for track in recommendations['tracks']]
            audio_features_list = self.sp.audio_features(track_ids)
            
            for i, track in enumerate(recommendations['tracks']):
                features = audio_features_list[i] if audio_features_list[i] else {}
                
                formatted_track = {
                    'id': track['id'],
                    'name': track['name'],
                    'artist': track['artists'][0]['name'],
                    'popularity': track['popularity'],
                    'preview_url': track['preview_url'],
                    'spotify_url': track['external_urls']['spotify'],
                    'duration_ms': track['duration_ms'],
                    'explicit': track['explicit'],

                    'danceability': features.get('danceability', 0.5),
                    'energy': features.get('energy', 0.5),
                    'valence': features.get('valence', 0.5),
                    'acousticness': features.get('acousticness', 0.5),
                    'instrumentalness': features.get('instrumentalness', 0.5),
                    'liveness': features.get('liveness', 0.5),
                    'speechiness': features.get('speechiness', 0.5),
                    'tempo': features.get('tempo', 120),
                    'loudness': features.get('loudness', -10)
                }
                formatted_tracks.append(formatted_track)
            
            return formatted_tracks
            
        except Exception as e:
            print(f"âŒ Error getting recommendations: {e}")
            return []
    
    def search_tracks(self, query: str, limit: int = 20) -> List[Dict]:
        """Search for tracks"""
        try:
            results = self.sp.search(q=query, type='track', limit=limit)
            
            formatted_tracks = []
            for track in results['tracks']['items']:
                formatted_track = {
                    'id': track['id'],
                    'name': track['name'],
                    'artist': track['artists'][0]['name'],
                    'popularity': track['popularity'],
                    'preview_url': track['preview_url'],
                    'spotify_url': track['external_urls']['spotify'],
                    'duration_ms': track['duration_ms'],
                    'explicit': track['explicit']
                }
                formatted_tracks.append(formatted_track)
            
            return formatted_tracks
            
        except Exception as e:
            print(f"âŒ Error searching tracks: {e}")
            return []