import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
import random
from typing import List, Dict, Any
from collections import defaultdict
from config.settings import Config

class RecommendationService:
    def __init__(self):
        """Initialize the recommendation service with ML models and configurations"""
        self.scaler = StandardScaler()
        self.feature_columns = [
            'danceability', 'energy', 'valence', 'acousticness',
            'instrumentalness', 'liveness', 'speechiness', 'tempo',
            'loudness', 'popularity'
        ]
        

        self.mood_feature_weights = {
            'happy': {
                'valence': 0.9, 'energy': 0.8, 'danceability': 0.7,
                'acousticness': 0.3, 'tempo_min': 100, 'tempo_max': 160
            },
            'sad': {
                'valence': 0.2, 'energy': 0.3, 'acousticness': 0.8,
                'instrumentalness': 0.4, 'tempo_min': 60, 'tempo_max': 100
            },
            'energetic': {
                'energy': 0.9, 'danceability': 0.8, 'loudness': 0.7,
                'tempo_min': 120, 'tempo_max': 180, 'valence': 0.7
            },
            'chill': {
                'energy': 0.4, 'valence': 0.6, 'acousticness': 0.6,
                'instrumentalness': 0.3, 'tempo_min': 70, 'tempo_max': 120
            },
            'romantic': {
                'valence': 0.6, 'energy': 0.4, 'acousticness': 0.7,
                'danceability': 0.5, 'tempo_min': 60, 'tempo_max': 100
            },
            'angry': {
                'energy': 0.9, 'loudness': 0.8, 'valence': 0.3,
                'tempo_min': 100, 'tempo_max': 200, 'danceability': 0.6
            },
            'nostalgic': {
                'valence': 0.5, 'energy': 0.4, 'acousticness': 0.6,
                'instrumentalness': 0.4, 'tempo_min': 80, 'tempo_max': 130
            },
            'confident': {
                'energy': 0.8, 'valence': 0.7, 'danceability': 0.7,
                'loudness': 0.6, 'tempo_min': 90, 'tempo_max': 140
            },
            'anxious': {
                'energy': 0.6, 'valence': 0.4, 'acousticness': 0.5,
                'tempo_min': 90, 'tempo_max': 130, 'danceability': 0.4
            },
            'melancholic': {
                'valence': 0.3, 'energy': 0.3, 'acousticness': 0.7,
                'instrumentalness': 0.6, 'tempo_min': 60, 'tempo_max': 90
            }
        }

    def calculate_mood_compatibility_score(self, track_features: Dict, mood_analysis: Dict) -> float:
        """Calculate how well a track matches the analyzed mood"""
        primary_mood = mood_analysis.get('primary_mood', 'chill').lower()
        energy_level = mood_analysis.get('energy_level', 5) / 10.0
        
        mood_prefs = self.mood_feature_weights.get(primary_mood, self.mood_feature_weights['chill'])
        
        compatibility_score = 0.0
        feature_count = 0
        
        # Calculate compatibility for each audio feature
        for feature, target_value in mood_prefs.items():
            if feature.endswith('_min') or feature.endswith('_max'):
                continue
                
            track_value = track_features.get(feature, 0.5)
            distance = abs(track_value - target_value)
            similarity = 1 - min(distance, 1.0)
            
            # Weight important features more heavily
            if feature in ['valence', 'energy']:
                similarity *= 1.5
            elif feature == 'danceability':
                similarity *= 1.2
                
            compatibility_score += similarity
            feature_count += 1
        
        # Handle tempo separately
        track_tempo = track_features.get('tempo', 120)
        tempo_min = mood_prefs.get('tempo_min', 60)
        tempo_max = mood_prefs.get('tempo_max', 180)
        
        if tempo_min <= track_tempo <= tempo_max:
            tempo_score = 1.0
        else:
            if track_tempo < tempo_min:
                distance = (tempo_min - track_tempo) / tempo_min
            else:
                distance = (track_tempo - tempo_max) / tempo_max
            tempo_score = max(0, 1 - distance)
        
        compatibility_score += tempo_score
        feature_count += 1
        
        # Factor in energy level compatibility
        track_energy = track_features.get('energy', 0.5)
        energy_compatibility = 1 - abs(track_energy - energy_level)
        compatibility_score += energy_compatibility * 1.3
        feature_count += 1
        
        final_score = compatibility_score / feature_count if feature_count > 0 else 0.5
        return min(max(final_score, 0.0), 1.0)

    def calculate_diversity_score(self, track: Dict, existing_tracks: List[Dict]) -> float:
        """Calculate diversity score to ensure playlist variety"""
        if not existing_tracks:
            return 1.0
            
        track_artist = track.get('artist', '').lower()
        existing_artists = [t.get('artist', '').lower() for t in existing_tracks]
        artist_count = existing_artists.count(track_artist)
        
        artist_diversity = max(0.2, 1.0 - (artist_count * 0.3))
        
        if len(existing_tracks) < 3:
            return artist_diversity
            
        # Calculate audio feature diversity
        existing_features = []
        for existing_track in existing_tracks[-5:]:
            features = []
            for feature in ['valence', 'energy', 'danceability', 'acousticness']:
                features.append(existing_track.get(feature, 0.5))
            existing_features.append(features)
        
        if existing_features:
            avg_features = np.mean(existing_features, axis=0)
            
            track_features = []
            for feature in ['valence', 'energy', 'danceability', 'acousticness']:
                track_features.append(track.get(feature, 0.5))
            
            distance = np.linalg.norm(np.array(track_features) - avg_features)
            feature_diversity = min(distance / 2.0, 1.0)
        else:
            feature_diversity = 0.7
            
        return (artist_diversity * 0.6) + (feature_diversity * 0.4)

    def rank_tracks_by_multiple_criteria(self, tracks: List[Dict], mood_analysis: Dict) -> List[Dict]:
        """Rank tracks using multiple scoring criteria"""
        scored_tracks = []
        selected_tracks = []
        
        for track in tracks:
            mood_score = self.calculate_mood_compatibility_score(track, mood_analysis)
            diversity_score = self.calculate_diversity_score(track, selected_tracks)
            popularity_boost = track.get('popularity', 50) / 100.0 * 0.1
            
            combined_score = (mood_score * 0.65) + (diversity_score * 0.25) + popularity_boost
            
            scored_track = track.copy()
            scored_track.update({
                'mood_compatibility': round(mood_score, 3),
                'diversity_score': round(diversity_score, 3),
                'combined_score': round(combined_score, 3)
            })
            
            scored_tracks.append(scored_track)
        
        return sorted(scored_tracks, key=lambda x: x['combined_score'], reverse=True)

    def filter_tracks_by_criteria(self, tracks: List[Dict], mood_analysis: Dict) -> List[Dict]:
        """Filter tracks based on various criteria"""
        filtered_tracks = []
        artist_counts = defaultdict(int)
        
        for track in tracks:
            mood_score = self.calculate_mood_compatibility_score(track, mood_analysis)
            if mood_score < Config.MIN_MOOD_COMPATIBILITY:
                continue
            
            artist = track.get('artist', '').lower()
            if artist_counts[artist] >= 3:
                continue
            
            duration_ms = track.get('duration_ms', 180000)
            if duration_ms < 30000 or duration_ms > 600000:
                continue
            
            filtered_tracks.append(track)
            artist_counts[artist] += 1
        
        return filtered_tracks

    def arrange_tracks_for_optimal_flow(self, tracks: List[Dict]) -> List[Dict]:
        """Arrange tracks in order for optimal listening experience"""
        if len(tracks) <= 3:
            return tracks
        
        tracks_with_energy = []
        for track in tracks:
            energy = track.get('energy', 0.5)
            valence = track.get('valence', 0.5)
            tempo = track.get('tempo', 120)
            
            energy_score = (energy * 0.5) + (valence * 0.3) + (min(tempo / 160.0, 1.0) * 0.2)
            track['energy_score'] = energy_score
            tracks_with_energy.append(track)
        
        sorted_by_energy = sorted(tracks_with_energy, key=lambda x: x['energy_score'])
        
        arranged_tracks = []
        total_tracks = len(sorted_by_energy)
        
        # Create optimal flow: medium start, build up, peak, wind down
        medium_start_idx = int(total_tracks * 0.4)
        medium_end_idx = int(total_tracks * 0.6)
        arranged_tracks.extend(sorted_by_energy[medium_start_idx:medium_end_idx])
        
        high_energy_tracks = sorted_by_energy[medium_end_idx:]
        arranged_tracks.extend(high_energy_tracks[:len(high_energy_tracks)//2])
        arranged_tracks.extend(high_energy_tracks[len(high_energy_tracks)//2:])
        
        low_energy_tracks = sorted_by_energy[:medium_start_idx]
        arranged_tracks.extend(low_energy_tracks[-3:] if len(low_energy_tracks) >= 3 else low_energy_tracks)
        
        # Remove energy_score from final output
        for track in arranged_tracks:
            track.pop('energy_score', None)
        
        return arranged_tracks[:Config.DEFAULT_PLAYLIST_SIZE]

    def generate_playlist_metadata(self, mood_analysis: Dict, tracks: List[Dict]) -> Dict:
        """Generate metadata for the final playlist"""
        primary_mood = mood_analysis.get('primary_mood', 'mixed').title()
        energy_level = mood_analysis.get('energy_level', 5)
        
        mood_titles = {
            'happy': ['Sunshine Vibes', 'Feel Good Hits', 'Happy Moments', 'Positive Energy'],
            'sad': ['Melancholic Moods', 'Rainy Day Reflections', 'Emotional Journey', 'Quiet Moments'],
            'energetic': ['High Energy Mix', 'Power Playlist', 'Pump Up Tracks', 'Energy Boost'],
            'chill': ['Chill Vibes', 'Relaxation Station', 'Easy Listening', 'Calm Waters'],
            'romantic': ['Love Songs', 'Romantic Evening', 'Heart & Soul', 'Love Vibes'],
            'confident': ['Confidence Boost', 'Power Moves', 'Boss Mode', 'Self-Assured'],
            'nostalgic': ['Memory Lane', 'Throwback Vibes', 'Nostalgic Journey', 'Time Machine']
        }
        
        mood_key = primary_mood.lower()
        title_options = mood_titles.get(mood_key, ['Custom Mix', 'Mood Playlist', 'Personal Mix'])
        title = random.choice(title_options)
        
        genres = mood_analysis.get('recommended_genres', [])
        genre_text = ', '.join(genres) if genres else 'various genres'
        
        description = f"A personalized playlist for your {primary_mood.lower()} mood. " \
                     f"Featuring {len(tracks)} carefully selected tracks from {genre_text}. " \
                     f"Energy level: {energy_level}/10. Created by AI mood analysis."
        
        total_duration = sum(track.get('duration_ms', 0) for track in tracks)
        duration_minutes = total_duration // 60000
        
        unique_artists = len(set(track.get('artist', '') for track in tracks))
        avg_popularity = np.mean([track.get('popularity', 50) for track in tracks])
        
        return {
            'title': title,
            'description': description,
            'mood': primary_mood,
            'energy_level': energy_level,
            'track_count': len(tracks),
            'duration_minutes': duration_minutes,
            'unique_artists': unique_artists,
            'average_popularity': round(avg_popularity, 1),
            'genres': genres,
            'created_by': 'AI Music Recommender',
            'mood_explanation': mood_analysis.get('mood_explanation', 'Mood analysis completed')
        }

    def create_complete_recommendation(self, candidate_tracks: List[Dict], mood_analysis: Dict) -> Dict:
        """Complete recommendation pipeline"""
        print(f"ðŸŽµ Processing {len(candidate_tracks)} candidate tracks...")
        
        filtered_tracks = self.filter_tracks_by_criteria(candidate_tracks, mood_analysis)
        print(f"âœ… Filtered to {len(filtered_tracks)} suitable tracks")
        
        if len(filtered_tracks) < Config.DEFAULT_PLAYLIST_SIZE:
            print(f"âš ï¸  Warning: Only {len(filtered_tracks)} tracks passed filtering")
        
        ranked_tracks = self.rank_tracks_by_multiple_criteria(filtered_tracks, mood_analysis)
        selected_tracks = ranked_tracks[:Config.DEFAULT_PLAYLIST_SIZE]
        print(f"ðŸŽ¯ Selected top {len(selected_tracks)} tracks")
        
        final_tracks = self.arrange_tracks_for_optimal_flow(selected_tracks)
        print(f"ðŸŽ¼ Arranged {len(final_tracks)} tracks for optimal listening flow")
        
        metadata = self.generate_playlist_metadata(mood_analysis, final_tracks)
        
        return {
            'metadata': metadata,
            'tracks': final_tracks,
            'mood_analysis': mood_analysis,
            'statistics': {
                'candidates_processed': len(candidate_tracks),
                'tracks_filtered': len(filtered_tracks),
                'final_track_count': len(final_tracks),
                'avg_mood_compatibility': round(np.mean([t.get('mood_compatibility', 0) for t in final_tracks]), 3),
                'avg_diversity_score': round(np.mean([t.get('diversity_score', 0) for t in final_tracks]), 3)
            }
        }