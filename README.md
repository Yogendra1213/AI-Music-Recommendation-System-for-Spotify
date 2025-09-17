# AI-Music-Recommendation-System-for-Spotify
This Project recommends your Songs based on your current mood and how was your day, just by giving a text prompt as input. This will create a 20 songs playlist directly in your spotify account which can then be consumed. 

A multi-agent, AI-powered music recommendation app that creates personalized playlists based on your mood and preferences by combining Google Gemini LLM, CrewAI, and Spotify API.

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [How It Works](#how-it-works)
- [Technologies](#technologies)
- [Setup & Installation](#setup--installation)
- [Usage](#usage)
- [Example](#example)
- [Results](#results)
- [Future Improvements](#future-improvements)

---

## Overview

Modern music listeners struggle to find songs that truly fit their mood. This project solves that problem by allowing users to describe their mood in natural language (e.g., “Feeling happy and nostalgic”) and automatically generating a mood-matching playlist using machine learning, natural language processing (NLP), and Spotify’s vast catalog.

---

## Features

- **Conversational Mood Input**: Just type how you feel — the system does the rest.
- **AI Mood Understanding**: Uses Gemini LLM to extract mood, energy, genre, and audio features.
- **Spotify Integration**: Gathers and filters relevant, market-aware tracks in real time.
- **Multi-Agent Orchestration**: Each step handled by a specialized CrewAI agent.
- **Resilient Recommendations**: Robust error handling, fallbacks, and diverse playlists.
- **User-friendly Output**: Colorful terminal tables, plus export/save options.
- **Privacy & Security**: Uses secure OAuth2 for Spotify login, keeping user data safe.

---

## How It Works

1. **User Input**: Enter your mood via the command line.
2. **Mood Analysis** (Agent: Mood Analysis Expert):  
   Parses mood, energy, and genres using Gemini AI.
3. **Data Collection** (Agent: Music Data Collector):
   Finds matching tracks from Spotify using those genres/features.
4. **Ranking & Filtering** (Agent: Music Recommendation Specialist):  
   Scores, filters, and narrows results to the best 20 tracks.
5. **Playlist Curation** (Agent: Playlist Curator):  
   Arranges songs for smooth flow, generates title and description.
6. **Output**: View or export playlist in your terminal.

---

## Technologies

- **Python 3.10+**
- [CrewAI](https://docs.crewai.com/) (multi-agent orchestration)
- [Google Gemini API](https://ai.google.dev/) (LLM/NLP)
- [Spotify Web API & Spotipy](https://spotipy.readthedocs.io/) (music data)
- [Rich](https://rich.readthedocs.io/) (beautiful CLI)
- Other: `pydantic`, `dotenv`, `requests`

---

## Setup & Installation

1. **Clone this repository**  
git clone https://github.com/your-username/ai-music-recommendation-system.git
cd ai-music-recommendation-system

2. **Install dependencies**  
pip3 install -r requirements.txt


3. **Set up environment variables**  
- Copy `.env.example` to `.env` and fill in:
  - `SPOTIFY_CLIENT_ID`
  - `SPOTIFY_CLIENT_SECRET`
  - `GEMINI_API_KEY`
  - `SPOTIFY_REDIRECT_URI` (`http://127.0.0.1:8888/callback`)
- Add redirect URI in your Spotify App Dashboard.

4. **First Run: Authenticate with Spotify**
- Launch the app and log in with your Spotify account in the browser.

---

## Usage

Run the application:

python3 main.py

- Follow the terminal prompts
- Enter your current mood
- View and save the generated playlist

---

## Example
Your mood description: Happy and nostalgic
🎵 Playlist Title: Sunshine Vibes


---

## Results

- Consistently produces relevant playlists for a wide variety of natural mood prompts.
- Playlists are diverse, coherent, and tailored to your energy and preferences.
- Interactive, error-resistant CLI experience with seamless Spotify connection.

---

## Future Improvements

- Add options to create Spotify playlists directly in your account
- Enable feedback loop for smarter long-term personalization
- Develop a web or desktop GUI
- Support for more streaming platforms

---

## Output
<img width="1019" height="578" alt="Screenshot 2025-09-17 at 21 01 28" src="https://github.com/user-attachments/assets/4845b640-77a8-44fc-b7ea-e20d5b584327" />
<img width="2052" height="1206" alt="image" src="https://github.com/user-attachments/assets/68af4733-4fca-4fa6-9561-9a6d1edf4af0" />

https://github.com/user-attachments/assets/6c999b59-072b-40be-813b-8755ff2d2c53



