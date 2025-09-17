from google import genai
import json
import re
import os
from typing import Dict, Any
from config.settings import Config

class GeminiService:
    def __init__(self):
        try:
            # Configure Gemini API
            genai.configure(api_key=Config.GEMINI_API_KEY)
            self.client = genai.Client()
            self.model = Config.GEMINI_MODEL
            self.use_fallback = False
            print("âœ… Connected to Gemini API successfully!")
        except Exception as e:
            print(f"âš ï¸ Gemini API failed to initialize: {e}")
            self.use_fallback = True
    
    def analyze_user_mood(self, user_text: str) -> Dict[str, Any]:
        """Analyze user's mood description using Gemini API"""
        
        if not self.use_fallback:
            try:
                return self._analyze_with_gemini(user_text)
            except Exception as e:
                print(f"âš ï¸ Gemini API failed ({str(e)[:50]}...), using intelligent fallback")
                self.use_fallback = True
                return self._intelligent_fallback_analysis(user_text)
        else:
            return self._intelligent_fallback_analysis(user_text)
    
    def _analyze_with_gemini(self, user_text: str) -> Dict[str, Any]:
        """Use Gemini API for mood analysis"""
        
        prompt = f"""You are an expert music psychologist and mood analyst. 
        Analyze the user's mood description and respond with ONLY a valid JSON object.

        User description: "{user_text}"

        Respond with JSON containing exactly these keys:
        {{
            "primary_mood": "one of: happy, sad, energetic, chill, angry, nostalgic, romantic, anxious, confident, melancholic",
            "energy_level": "number from 1-10",
            "recommended_genres": ["2-4 music genres as strings"],
            "mood_explanation": "brief explanation of your analysis",
            "audio_features": {{
                "valence": "float 0.0-1.0",
                "energy": "float 0.0-1.0", 
                "danceability": "float 0.0-1.0",
                "acousticness": "float 0.0-1.0"
            }}
        }}

        Consider context clues like activities, relationships, achievements, weather, time of day.
        Respond with ONLY the JSON, no other text."""


        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt
        )
        

        response_text = response.text.strip()
        

        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            try:
                mood_analysis = json.loads(json_match.group())
                

                required_keys = ['primary_mood', 'energy_level', 'recommended_genres', 'mood_explanation', 'audio_features']
                if all(key in mood_analysis for key in required_keys):
                    return mood_analysis
                else:
                    print("âš ï¸ Gemini response missing required keys, using fallback")
                    return self._intelligent_fallback_analysis(user_text)
                    
            except json.JSONDecodeError as e:
                print(f"âš ï¸ Failed to parse Gemini JSON response: {e}")
                return self._intelligent_fallback_analysis(user_text)
        else:
            print("âš ï¸ No JSON found in Gemini response, using fallback")
            return self._intelligent_fallback_analysis(user_text)
    
    def _intelligent_fallback_analysis(self, user_text: str) -> Dict[str, Any]:
        """Enhanced fallback analysis with sophisticated keyword matching"""
        text_lower = user_text.lower()
        

        mood_patterns = {
            'happy': {
                'keywords': ['happy', 'great', 'awesome', 'excited', 'fantastic', 'amazing', 'wonderful', 'cheerful', 'joyful', 'celebrate', 'good', 'excellent', 'thrilled', 'delighted', 'ecstatic'],
                'context': ['promotion', 'achievement', 'success', 'party', 'celebration', 'win', 'accomplished', 'graduated', 'passed'],
                'energy': 8,
                'genres': ['pop', 'indie', 'electronic', 'dance'],
                'audio': {'valence': 0.8, 'energy': 0.7, 'danceability': 0.7, 'acousticness': 0.3}
            },
            'energetic': {
                'keywords': ['energetic', 'pumped', 'motivated', 'workout', 'exercise', 'active', 'ready', 'go', 'power', 'fired up', 'charged', 'hyped', 'adrenaline', 'intense'],
                'context': ['gym', 'workout', 'exercise', 'running', 'sports', 'competition', 'challenge', 'training', 'marathon'],
                'energy': 9,
                'genres': ['electronic', 'rock', 'pop', 'hip-hop'],
                'audio': {'valence': 0.7, 'energy': 0.9, 'danceability': 0.8, 'acousticness': 0.2}
            },
            'sad': {
                'keywords': ['sad', 'down', 'upset', 'depressed', 'blue', 'melancholy', 'heartbroken', 'crying', 'disappointed', 'hurt', 'lonely', 'devastated'],
                'context': ['breakup', 'loss', 'failure', 'rejection', 'fired', 'ended', 'died', 'goodbye'],
                'energy': 3,
                'genres': ['indie', 'alternative', 'acoustic', 'folk'],
                'audio': {'valence': 0.3, 'energy': 0.4, 'danceability': 0.3, 'acousticness': 0.7}
            },
            'chill': {
                'keywords': ['chill', 'relax', 'calm', 'peaceful', 'lazy', 'unwind', 'rest', 'background', 'quiet', 'serene', 'tranquil'],
                'context': ['sunday', 'weekend', 'vacation', 'spa', 'meditation', 'reading', 'sunset'],
                'energy': 5,
                'genres': ['indie', 'alternative', 'ambient', 'jazz'],
                'audio': {'valence': 0.6, 'energy': 0.4, 'danceability': 0.4, 'acousticness': 0.6}
            },
            'angry': {
                'keywords': ['angry', 'mad', 'furious', 'annoyed', 'frustrated', 'rage', 'pissed', 'irritated', 'outraged'],
                'context': ['traffic', 'argument', 'boss', 'unfair', 'betrayed', 'cheated', 'lied'],
                'energy': 8,
                'genres': ['rock', 'metal', 'punk', 'electronic'],
                'audio': {'valence': 0.3, 'energy': 0.9, 'danceability': 0.6, 'acousticness': 0.2}
            },
            'romantic': {
                'keywords': ['love', 'romantic', 'date', 'partner', 'crush', 'valentine', 'kiss', 'heart', 'soulmate'],
                'context': ['dinner', 'anniversary', 'proposal', 'wedding', 'honeymoon', 'valentine'],
                'energy': 5,
                'genres': ['r&b', 'soul', 'indie', 'acoustic'],
                'audio': {'valence': 0.6, 'energy': 0.4, 'danceability': 0.5, 'acousticness': 0.7}
            },
            'confident': {
                'keywords': ['confident', 'boss', 'powerful', 'strong', 'achieve', 'success', 'unstoppable', 'winning'],
                'context': ['presentation', 'interview', 'leadership', 'promotion', 'business', 'meeting'],
                'energy': 7,
                'genres': ['hip-hop', 'pop', 'electronic', 'rock'],
                'audio': {'valence': 0.7, 'energy': 0.8, 'danceability': 0.7, 'acousticness': 0.3}
            }
        }
        
        # Calculate mood scores
        mood_scores = {}
        for mood, pattern in mood_patterns.items():
            score = 0
            
            # Keyword matching
            for keyword in pattern['keywords']:
                if keyword in text_lower:
                    score += 2
            
            # Context matching (weighted higher)
            for context in pattern.get('context', []):
                if context in text_lower:
                    score += 1.5
            
            if score > 0:
                mood_scores[mood] = score
        

        if mood_scores:
            primary_mood = max(mood_scores, key=mood_scores.get)
        else:
            primary_mood = 'chill'  # default
        

        config = mood_patterns.get(primary_mood, mood_patterns['chill'])
        
        return {
            'primary_mood': primary_mood,
            'energy_level': config['energy'],
            'recommended_genres': config['genres'],
            'mood_explanation': f"Advanced keyword analysis detected {primary_mood} mood from your description",
            'audio_features': config['audio']
        }