# pages/Live_Scorecards.py
import streamlit as st
import requests
import pandas as pd

# 🔑 Your RapidAPI credentials
API_URL = "https://cricbuzz-cricket.p.rapidapi.com/matches/v1/live"
HEADERS = {
    "x-rapidapi-key": "67e277c289msh8d5cc9c18787256p1b027fjsnad69f0ac51a0",
    "x-rapidapi-host": "cricbuzz-cricket.p.rapidapi.com"
}

# 🏏 Function to fetch live matches
def get_live_matches():
    try:
        response = requests.get(API_URL, headers=HEADERS)
        data = response.json()
        return data.get("matches", [])
    except Exception as e:
        st.error(f"API Error: {e}")
        return []

# ---------------- UI ----------------
st.title("🏏 Live Cricket Scorecards")

matches = get_live_matches()

if matches:
    for match in matches[:5]:  # show only first 5 matches
        st.subheader(f"{match['matchInfo']['team1']['teamName']} 🆚 {match['matchInfo']['team2']['teamName']}")

        st.write("📍 Venue:", match['matchInfo'].get("venueInfo", {}).get("ground", "N/A"))
        st.write("📌 Status:", match['matchInfo'].get("status", "N/A"))

        # 🏏 Batting score
        if "score" in match and "batTeam" in match["score"]:
            bat_team = match["score"]["batTeam"]["teamName"]
            runs = match["score"]["batTeam"]["score"]
            wickets = match["score"]["batTeam"]["wickets"]
            overs = match["score"]["batTeam"]["overs"]

            st.success(f"{bat_team} - {runs}/{wickets} in {overs} overs")

        st.markdown("---")
else:
    st.warning("⚠️ No live matches right now!")
