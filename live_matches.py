# pages/live_matches.py
import streamlit as st
import requests

# Cricbuzz API Base URL
BASE_URL = "https://cricbuzz-cricket.p.rapidapi.com"

# API Headers (replace with your RapidAPI key)
HEADERS = {
    "x-rapidapi-host": "cricbuzz-cricket.p.rapidapi.com",
    "x-rapidapi-key": "67e277c289msh8d5cc9c18787256p1b027fjsnad69f0ac51a0"   # 🔑 replace with your key
}


def show():
    st.header("📺 Live Cricket Matches")

    url = f"{BASE_URL}/matches/v1/live"

    try:
        response = requests.get(url, headers=HEADERS, timeout=10)

        if response.status_code == 200:
            data = response.json()

            if "typeMatches" in data:
                for match_type in data["typeMatches"]:
                    st.subheader(f"🏆 {match_type['matchType']} Matches")

                    for series in match_type.get("seriesMatches", []):
                        series_name = series.get("seriesAdWrapper", {}).get("seriesName", "Unknown Series")
                        st.markdown(f"### 📌 {series_name}")

                        matches = series.get("seriesAdWrapper", {}).get("matches", [])
                        for m in matches:
                            match_info = m.get("matchInfo", {})
                            score_details = m.get("matchScore", {})

                            # Extract team info
                            team1 = match_info.get("team1", {}).get("teamName", "Team 1")
                            team2 = match_info.get("team2", {}).get("teamName", "Team 2")
                            venue = match_info.get("venueInfo", {}).get("ground", "Unknown Venue")
                            state = match_info.get("state", "Match status not available")

                            # Extract score details
                            t1_score = score_details.get("team1Score", {})
                            t2_score = score_details.get("team2Score", {})

                            t1_runs = t1_score.get("inngs1", {}).get("runs", "-")
                            t1_wkts = t1_score.get("inngs1", {}).get("wickets", "-")
                            t1_overs = t1_score.get("inngs1", {}).get("overs", "-")

                            t2_runs = t2_score.get("inngs1", {}).get("runs", "-")
                            t2_wkts = t2_score.get("inngs1", {}).get("wickets", "-")
                            t2_overs = t2_score.get("inngs1", {}).get("overs", "-")

                            # Display match info
                            st.write(f"**{team1}** 🆚 **{team2}**")
                            st.write(f"📍 Venue: {venue}")
                            st.write(f"📢 Status: {state}")

                            col1, col2 = st.columns(2)
                            with col1:
                                st.info(f"{team1}: {t1_runs}/{t1_wkts} ({t1_overs} ov)")
                            with col2:
                                st.info(f"{team2}: {t2_runs}/{t2_wkts} ({t2_overs} ov)")

                            st.markdown("---")

            else:
                st.warning("No live matches available right now.")

        else:
            st.error(f"❌ API Error: {response.status_code}")

    except Exception as e:
        st.error(f"⚠️ Failed to fetch data: {e}")
