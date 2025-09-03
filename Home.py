import streamlit as st

# --- Title & Intro ---
st.set_page_config(page_title="Cricbuzz LiveStats", layout="wide")
st.title("🏏 Cricbuzz LiveStats Dashboard")
st.markdown("Welcome to **Cricbuzz LiveStats**, an interactive cricket analytics dashboard powered by the Cricbuzz API and Streamlit.")

# --- About Project ---
st.header("📌 Project Overview")
st.write("""
The Cricbuzz LiveStats project delivers a comprehensive and user-friendly cricket analytics dashboard.
It allows users to:
- View **live matches** with detailed scorecards.
- Explore **top player statistics** (batting & bowling).
- Perform **CRUD operations** on players & matches for learning.
- Understand cricket insights using data visualization.

This project is designed for **data enthusiasts, cricket fans, and learners** who want to understand how APIs, databases, and Streamlit can work together.
""")

# --- Tools Used ---
st.header("🛠️ Tools & Technologies")
st.markdown("""
- **Python** (backend logic & API handling)  
- **Streamlit** (interactive web dashboard)  
- **SQLite/MySQL/Postgres** (database storage & CRUD operations)  
- **Cricbuzz API** (live match and stats data)  
- **Pandas & Matplotlib/Altair** (data analysis & visualization)  
""")

# --- Instructions ---
st.header("📖 How to Use the Dashboard")
st.write("""
1. Go to **Live Matches** page → See current cricket matches with scorecards.  
2. Go to **Top Player Stats** page → View batting & bowling leaders.  
3. Go to **CRUD Operations** page → Add, Update, Delete players and match records.  
4. Use the sidebar to navigate between different pages.  
5. Check project documentation for setup & developer notes.
""")

# --- Project Links ---
st.markdown("""
- 📘 [Project Documentation](https://github.com/yourusername/cricbuzz_livestats/blob/main/README.md)  
- 📁 Folder Structure:
""")

st.code("""
cricbuzz_livestats/
│── app.py                
│── pages/
│   ├── Home.py
│   ├── live_matches.py
│   ├── top_stats.py
│   ├── sql_queries.py
│   ├── crud_operations.py   
│── utils/
│   ├── db_connection.py
│── cricbuzz.db (SQLite)
│── requirements.txt
│── README.md
""", language="bash")
