from crewai import Crew, Task, Process
from agents.mood_analyzer_agent import mood_analyzer_agent
from agents.data_collector_agent import data_collector_agent
from agents.recommendation_agent import recommendation_agent
from agents.playlist_curator_agent import playlist_curator_agent

class MusicRecommendationCrew:
    def __init__(self):

        self.mood_analysis_task = Task(
            description="""
            Analyze the user's mood description: "{user_input}"
            
            Use the Mood Analysis Tool to extract:
            1. Primary mood (happy, sad, energetic, chill, etc.)
            2. Energy level (1-10 scale)
            3. Recommended_genres: Use ONLY these valid Spotify genres: 
              [pop, rock, indie, electronic, hip-hop, jazz, classical, country, soul, latin, blues, reggae, funk, alternative, metal, folk, world-music]
            4. Audio feature preferences (valence, energy, danceability, acousticness as floats 0.0-1.0)
            5. Explanation of the analysis
            
            IMPORTANT: Ensure recommended_genres contains only valid Spotify seed genres.
            IMPORTANT: No Bollywood/Indian genres - use 'world-music' instead.
        
            """,
            agent=mood_analyzer_agent,
            expected_output="JSON object with primary_mood, energy_level, recommended_genres (valid Spotify genres), mood_explanation, and audio_features dictionary"
        )
        
        self.data_collection_task = Task(
            description="""
            Based on the mood analysis, collect music tracks from Spotify using these tools:
            
            1. Use Spotify Recommendation Tool with BOTH parameters:
               - genres: Use the valid genres from mood analysis
               - audio_features: Use the audio_features dictionary from mood analysis
               - limit: Set to 35-50 tracks
            
            2. Also use Spotify Search Tool for variety:
               - Search for mood-related terms (e.g., "happy songs", "chill music")
               - Limit searches to 15-20 tracks each
            
            CRITICAL: When calling Spotify Recommendation Tool, ALWAYS include:
            - genres (list of valid Spotify genres)
            - audio_features (dict with valence, energy, danceability, acousticness)
            - limit (integer)
            
            Collect 40-50 diverse tracks total.
            """,
            agent=data_collector_agent,
            expected_output="List of 40-50 tracks with metadata including name, artist, popularity, and audio features",
            context=[self.mood_analysis_task]
        )
        
        self.recommendation_task = Task(
            description="""
            From the collected tracks, select and rank the best 20 tracks:
            
            1. Use Track Filtering Tool to remove unsuitable tracks
            2. Use Track Ranking Tool to score tracks by mood compatibility
            3. Ensure variety in artists (max 2-3 tracks per artist)
            4. Balance popular and lesser-known tracks
            5. Maintain mood coherence throughout
            
            Return exactly 20 tracks optimized for the user's mood.
            """,
            agent=recommendation_agent,
            expected_output="Ranked list of exactly 20 tracks with relevance scores",
            context=[self.mood_analysis_task, self.data_collection_task]
        )
        
        self.playlist_creation_task = Task(
            description="""
            Create the final playlist from the 20 recommended tracks:
            
            1. Use Track Arrangement Tool to order tracks for optimal flow
            2. Use Playlist Metadata Tool to create title and description
            3. Ensure smooth energy transitions throughout the playlist
            4. Create engaging metadata that reflects the user's mood
            
            Format the final output as a complete playlist ready for the user.
            """,
            agent=playlist_curator_agent,
            expected_output="Complete playlist with ordered tracks, title, and description",
            context=[self.mood_analysis_task, self.recommendation_task]
        )
        

        self.crew = Crew(
            agents=[mood_analyzer_agent, data_collector_agent, recommendation_agent, playlist_curator_agent],
            tasks=[self.mood_analysis_task, self.data_collection_task, self.recommendation_task, self.playlist_creation_task],
            process=Process.sequential,
            verbose=True
        )
    

    def create_mood_playlist(self, user_input: str):
        """Create playlist with comprehensive error handling"""
        try:

            result = self.crew.kickoff(inputs={'user_input': user_input})
            

            if hasattr(result, 'raw') and ('Track Count: 0' in result.raw or 'empty lists' in result.raw):
                print("⚠️ CrewAI returned empty results, trying direct approach...")
                return self.create_direct_playlist_fallback(user_input)
            
            return result
            
        except Exception as e:
            error_str = str(e)
            if "429" in error_str or "quota" in error_str.lower():
                print("⚠️ Rate limit exceeded, using direct approach...")
            elif "invalid_client" in error_str.lower():
                print("❌ Spotify authentication failed, check your credentials")
            else:
                print(f"❌ CrewAI failed: {e}")
            
            return self.create_direct_playlist_fallback(user_input)

    def create_direct_playlist_fallback(self, user_input: str):
        """Direct playlist creation without agents"""
        try:
            from services.spotify_service import SpotifyService
            import json
            
            print("🎵 Creating playlist with direct Spotify integration...")
            
            # Simple mood analysis
            text_lower = user_input.lower()
            
            if any(word in text_lower for word in ['sad', 'low', 'down', 'melancholic']):
                mood_data = {
                    'playlist_title': 'Melancholic Reflections',
                    'playlist_description': 'A playlist for your reflective mood',
                    'tracks': [
                        {'name': 'Mad World', 'artist': 'Gary Jules', 'spotify_url': 'https://open.spotify.com/search/mad%20world%20gary%20jules'},
                        {'name': 'Hurt', 'artist': 'Johnny Cash', 'spotify_url': 'https://open.spotify.com/search/hurt%20johnny%20cash'},
                        {'name': 'Black', 'artist': 'Pearl Jam', 'spotify_url': 'https://open.spotify.com/search/black%20pearl%20jam'},
                        {'name': 'Creep', 'artist': 'Radiohead', 'spotify_url': 'https://open.spotify.com/search/creep%20radiohead'},
                        {'name': 'Everybody Hurts', 'artist': 'R.E.M.', 'spotify_url': 'https://open.spotify.com/search/everybody%20hurts%20rem'},
                        {'name': 'Tears in Heaven', 'artist': 'Eric Clapton', 'spotify_url': 'https://open.spotify.com/search/tears%20in%20heaven'},
                        {'name': 'Hallelujah', 'artist': 'Leonard Cohen', 'spotify_url': 'https://open.spotify.com/search/hallelujah%20leonard%20cohen'},
                        {'name': 'The Sound of Silence', 'artist': 'Simon & Garfunkel', 'spotify_url': 'https://open.spotify.com/search/sound%20of%20silence'},
                        {'name': 'Yesterday', 'artist': 'The Beatles', 'spotify_url': 'https://open.spotify.com/search/yesterday%20beatles'},
                        {'name': 'Skinny Love', 'artist': 'Bon Iver', 'spotify_url': 'https://open.spotify.com/search/skinny%20love%20bon%20iver'}
                    ]
                }
            else:
                # Default happy/neutral playlist
                mood_data = {
                    'playlist_title': 'Feel Good Vibes',
                    'playlist_description': 'A playlist to lift your spirits',
                    'tracks': [
                        {'name': 'Happy', 'artist': 'Pharrell Williams', 'spotify_url': 'https://open.spotify.com/search/happy%20pharrell'},
                        {'name': 'Good as Hell', 'artist': 'Lizzo', 'spotify_url': 'https://open.spotify.com/search/good%20as%20hell%20lizzo'},
                        {'name': 'Uptown Funk', 'artist': 'Mark Ronson ft. Bruno Mars', 'spotify_url': 'https://open.spotify.com/search/uptown%20funk'},
                        {'name': 'Can\'t Stop the Feeling!', 'artist': 'Justin Timberlake', 'spotify_url': 'https://open.spotify.com/search/cant%20stop%20feeling'},
                        {'name': 'Walking on Sunshine', 'artist': 'Katrina and the Waves', 'spotify_url': 'https://open.spotify.com/search/walking%20on%20sunshine'},
                    ]
                }
            
            # Format as CrewOutput-like object
            class DirectOutput:
                def __init__(self, data):
                    self.raw = json.dumps(data)
                    self.json_dict = data
            
            return DirectOutput(mood_data)
            
        except Exception as e:
            print(f"❌ Direct fallback failed: {e}")
            # Ultimate fallback
            empty_data = {
                'playlist_title': 'AI Music Playlist',
                'playlist_description': 'Unable to generate recommendations at this time',
                'tracks': []
            }
            
            class DirectOutput:
                def __init__(self, data):
                    self.raw = json.dumps(data)
                    self.json_dict = data
            
            return DirectOutput(empty_data)



    def create_mood_playlist_with_fallback(self, user_input: str):
        """Create playlist with intelligent fallback"""
        try:

            print("ðŸ§  Analyzing mood...")
            mood_analysis = self._analyze_mood_with_rate_limit(user_input)
            
            print("ðŸŽµ Getting music recommendations...")
            candidate_tracks = self._get_spotify_tracks_safe(mood_analysis)
            
            print("ðŸŽ¯ Creating final playlist...")
            if len(candidate_tracks) >= 10:
                final_recommendation = self.recommendation_service.create_complete_recommendation(
                    candidate_tracks, mood_analysis
                )
                return final_recommendation
            else:
                print("âš ï¸ Using enhanced fallback mode")
                return self._create_fallback_playlist(user_input)
                
        except Exception as e:
            print(f"âŒ Error: {e}, using fallback")
            return self._create_fallback_playlist(user_input)

    def _get_spotify_tracks_safe(self, mood_analysis):
        """Get Spotify tracks with genre validation"""
        genres = mood_analysis.get('recommended_genres', ['pop'])

        safe_genres = []
        for genre in genres:
            if genre == 'r-n-b':
                safe_genres.append('soul')
            elif genre in ['pop', 'rock', 'indie', 'electronic', 'hip-hop', 'jazz', 'soul']:
                safe_genres.append(genre)
        
        if not safe_genres:
            safe_genres = ['pop', 'indie']
        
        audio_features = mood_analysis.get('audio_features', {
            'valence': 0.6, 'energy': 0.6, 'danceability': 0.6, 'acousticness': 0.4
        })
        
        return self.spotify_service.get_recommendations(safe_genres, audio_features, limit=30)