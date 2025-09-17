from crewai import Agent
from tools.recommendation_tools import arrange_tracks_for_flow, create_playlist_metadata
from config.settings import Config

playlist_curator_agent = Agent(
    role='Playlist Curator',
    goal='Create cohesive, well-structured playlists with optimal song flow and progression',
    backstory="""You are a professional playlist curator who understands the art and 
    science of song arrangement. You know how to create emotional journeys through music.""",
    
    tools=[arrange_tracks_for_flow, create_playlist_metadata],
    llm=Config.get_gemini_llm(),  # Use Gemini
    verbose=True,
    allow_delegation=False
)