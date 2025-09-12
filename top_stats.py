# pages/top_stats.py
import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt

# Cricbuzz API Base URL
BASE_URL = "https://cricbuzz-cricket.p.rapidapi.com"

# API Headers (replace with your RapidAPI key)
HEADERS = {
    "x-rapidapi-host": "cricbuzz-cricket.p.rapidapi.com",
    "x-rapidapi-key": "67e277c289msh8d5cc9c18787256p1b027fjsnad69f0ac51a0"   # 🔑 replace with your key
}


def fetch_stats(stat_type="batting", format="odi"):
    """
    Fetch top stats from Cricbuzz API.
    stat_type: "batting" or "bowling"
    format: "odi", "t20", "test"
    """
    try:
        url = f"{BASE_URL}/stats/v1/topstats/{stat_type}?formatType={format}"
        response = requests.get(url, headers=HEADERS)

        if response.status_code == 200:
            return response.json().get("stats", [])
        else:
            st.error(f"Failed to fetch {stat_type} stats ❌ (status {response.status_code})")
            return []
    except Exception as e:
        st.error(f"Error fetching {stat_type} stats: {e}")
        return []


def show():
    st.header("📊 Top Cricket Stats")

    # Select cricket format
    format_choice = st.selectbox(
        "📌 Select Format",
        ["odi", "t20", "test"],
        format_func=lambda x: x.upper()
    )

    st.markdown("---")

    # --- Top Batting Stats ---
    st.subheader(f"🏏 Top Batting Stats ({format_choice.upper()})")

    batting_stats = fetch_stats("batting", format_choice)

    if batting_stats:
        df_bat = pd.DataFrame(batting_stats)
        df_bat = df_bat[["name", "runs", "average", "strikeRate", "hundreds"]]
        df_bat.columns = ["Player", "Runs", "Average", "Strike Rate", "100s"]

        st.dataframe(df_bat)

        # Plot top 5
        fig, ax = plt.subplots()
        top5 = df_bat.head(5)
        ax.bar(top5["Player"], top5["Runs"])
        ax.set_title(f"Top 5 Run Scorers - {format_choice.upper()}")
        ax.set_ylabel("Runs")
        plt.xticks(rotation=30)
        st.pyplot(fig)

    else:
        st.info("No batting stats available.")

    st.markdown("---")

    # --- Top Bowling Stats ---
    st.subheader(f"🎯 Top Bowling Stats ({format_choice.upper()})")

    bowling_stats = fetch_stats("bowling", format_choice)

    if bowling_stats:
        df_bowl = pd.DataFrame(bowling_stats)
        df_bowl = df_bowl[["name", "wickets", "average", "economy", "strikeRate"]]
        df_bowl.columns = ["Player", "Wickets", "Average", "Economy", "Strike Rate"]

        st.dataframe(df_bowl)

        # Plot top 5
        fig, ax = plt.subplots()
        top5 = df_bowl.head(5)
        ax.bar(top5["Player"], top5["Wickets"], color="orange")
        ax.set_title(f"Top 5 Wicket Takers - {format_choice.upper()}")
        ax.set_ylabel("Wickets")
        plt.xticks(rotation=30)
        st.pyplot(fig)

    else:
        st.info("No bowling stats available.")

    st.success("✅ Use the dropdown above to switch between Test, ODI, and T20 formats!")
