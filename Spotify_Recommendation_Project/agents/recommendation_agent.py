from crewai import Agent
from tools.recommendation_tools import rank_tracks_by_relevance, filter_tracks_by_criteria
from config.settings import Config

recommendation_agent = Agent(
    role='Music Recommendation Specialist',
    goal='Intelligently rank and filter music recommendations to create the perfect match for user mood',
    backstory="""You are an AI music curator with sophisticated understanding of how to 
    match music to human emotions. You can analyze track characteristics, popularity, and 
    relevance to create personalized recommendations.""",
    
    tools=[rank_tracks_by_relevance, filter_tracks_by_criteria],
    llm=Config.get_gemini_llm(),  # Use Gemini
    verbose=True,
    allow_delegation=False
)