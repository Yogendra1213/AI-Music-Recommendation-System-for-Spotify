from crewai import Agent
from tools.spotify_tools import get_spotify_recommendations, search_tracks_by_mood
from config.settings import Config

data_collector_agent = Agent(
    role='Music Data Collector',
    goal='Gather relevant music tracks from Spotify based on mood analysis and preferences',
    backstory="""You are a music discovery expert with extensive knowledge of Spotify's 
    catalog and recommendation systems. You know how to efficiently search for and collect 
    music that matches specific moods, genres, and audio characteristics.""",
    
    tools=[get_spotify_recommendations, search_tracks_by_mood],
    llm=Config.get_gemini_llm(),  # Use Gemini
    verbose=True,
    allow_delegation=False
)