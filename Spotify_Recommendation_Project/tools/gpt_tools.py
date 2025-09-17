from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field
import google.generativeai as genai  
import json
import re
import os

class MoodAnalysisInput(BaseModel):
    """Input schema for mood analysis."""
    user_description: str = Field(..., description="User's mood description text")

class MoodAnalysisTool(BaseTool):
    name: str = "Mood Analysis Tool"
    description: str = ("Analyze user's mood description using Gemini and extract mood, energy level, "
                        "and recommended genres for music recommendation.")
    args_schema: Type[BaseModel] = MoodAnalysisInput

    def _run(self, user_description: str) -> dict:
        """Execute mood analysis using Gemini API"""
        try:
            
            genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
            model = genai.GenerativeModel('gemini-2.5-flash')  
            
            prompt = f"""Analyze this user's mood and respond with ONLY valid JSON:

User: "{user_description}"

Return JSON with:
- primary_mood: one of (happy, sad, energetic, chill, angry, nostalgic, romantic, anxious, confident, melancholic)
- energy_level: number 1-10
- recommended_genres: array of 2-4 VALID Spotify genres (pop, rock, indie, electronic, hip-hop, jazz, classical, country, r-n-b, latin)
- mood_explanation: brief explanation
- audio_features: object with valence, energy, danceability, acousticness (0.0-1.0)

JSON only:"""

            
            response = model.generate_content(prompt)
            
            
            response_text = response.text.strip()
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            
            if json_match:
                mood_data = json.loads(json_match.group())
                
                mood_data['recommended_genres'] = self._fix_spotify_genres(mood_data.get('recommended_genres', []))
                return mood_data
            else:
                return self._fallback_analysis(user_description)
                
        except Exception as e:
            print(f"Gemini analysis failed: {e}, using fallback")
            return self._fallback_analysis(user_description)
    
    def _fix_spotify_genres(self, genres):
        """Fix invalid Spotify genres"""
        
        genre_mapping = {
            'bollywood': 'world-music',
            'indian pop': 'pop',
            'filmi': 'world-music',
            'punjabi': 'world-music',
            'tamil': 'world-music',
            'hindi': 'world-music'
        }
        
        valid_genres = []
        for genre in genres:
            genre_lower = genre.lower()
            if genre_lower in genre_mapping:
                valid_genres.append(genre_mapping[genre_lower])
            elif genre_lower in ['pop', 'rock', 'indie', 'electronic', 'hip-hop', 'jazz', 'classical', 'country', 'r-n-b', 'latin', 'blues', 'reggae', 'funk', 'soul', 'gospel', 'folk', 'alternative', 'metal', 'punk', 'disco', 'house', 'techno', 'ambient', 'world-music']:
                valid_genres.append(genre_lower)
        
        
        if not valid_genres:
            valid_genres = ['pop', 'indie', 'alternative']
        
        return valid_genres[:4]  
    
    def _fallback_analysis(self, user_text: str) -> dict:
        """Enhanced fallback analysis"""
        text_lower = user_text.lower()
        
        
        if any(word in text_lower for word in ['happy', 'great', 'awesome', 'excited', 'fantastic']):
            return {
                "primary_mood": "happy",
                "energy_level": 8,
                "recommended_genres": ["pop", "indie", "electronic"],
                "mood_explanation": "Detected positive sentiment from keywords",
                "audio_features": {"valence": 0.8, "energy": 0.7, "danceability": 0.7, "acousticness": 0.3}
            }
        elif any(word in text_lower for word in ['sad', 'down', 'upset', 'tired']):
            return {
                "primary_mood": "sad",
                "energy_level": 3,
                "recommended_genres": ["indie", "alternative", "folk"],
                "mood_explanation": "Detected melancholic sentiment from keywords",
                "audio_features": {"valence": 0.3, "energy": 0.4, "danceability": 0.3, "acousticness": 0.7}
            }
        elif any(word in text_lower for word in ['energetic', 'pumped', 'workout', 'exercise']):
            return {
                "primary_mood": "energetic",
                "energy_level": 9,
                "recommended_genres": ["electronic", "rock", "hip-hop"],
                "mood_explanation": "Detected high energy from keywords",
                "audio_features": {"valence": 0.7, "energy": 0.9, "danceability": 0.8, "acousticness": 0.2}
            }
        else:
            return {
                "primary_mood": "chill",
                "energy_level": 5,
                "recommended_genres": ["indie", "alternative", "ambient"],
                "mood_explanation": "Neutral sentiment detected",
                "audio_features": {"valence": 0.5, "energy": 0.5, "danceability": 0.5, "acousticness": 0.5}
            }


analyze_mood_from_text = MoodAnalysisTool()