import streamlit as st
import requests
import pandas as pd

# RapidAPI setup
HEADERS = {
    "x-rapidapi-key": "https://cricbuzz-cricket.p.rapidapi.com/matches/v1/live",  # 🔑 Replace with your actual key
    "x-rapidapi-host": "unofficial-cricbuzz.p.rapidapi.com"
}
URL = "https://unofficial-cricbuzz.p.rapidapi.com/stats/get-icc-rankings"

st.title("🏏 Top Player Stats (ICC Rankings)")

# Dropdowns for user selection
category = st.selectbox("Category", ["batsmen", "bowlers", "all-rounders"])
format_type = st.selectbox("Format", ["test", "odi", "t20"])
gender = st.radio("Gender", ["Men", "Women"])

params = {
    "category": category,
    "formatType": format_type,
    "isWomen": "1" if gender == "Women" else "0"
}

if st.button("Fetch Top Players"):
    resp = requests.get(URL, headers=HEADERS, params=params)
    if resp.status_code == 200:
        data = resp.json().get("rank", [])
        if data:
            df = pd.DataFrame(data)
            df = df.rename(columns={"name": "Player", "country": "Country", "rank": "Rank", "rating": "Rating"})
            st.dataframe(df[["Rank", "Player", "Country", "Rating"]].head(10))
        else:
            st.warning("No data returned from API.")
    else:
        st.error(f"API Error {resp.status_code}: {resp.text}")
