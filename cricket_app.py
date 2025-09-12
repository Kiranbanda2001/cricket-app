import sys, os
sys.path.append(os.path.dirname(__file__))

import streamlit as st
from cricbuzz_livestats.utils.db_connection import init_db
from pages import home, live_matches, top_stats, sql_queries, crud_operations


def main():
    # Initialize database
    init_db()

    st.set_page_config(
        page_title="🏏 Cricbuzz Live Dashboard",
        layout="wide"
    )
    
    st.markdown(
    """
    <div style="text-align:center; padding:20px; background-color:#f0f2f6; 
                border-radius:15px; border:2px solid #001f3f; margin-bottom:20px;">
        <h1 style="color:#0A1172;">🏏 Cricbuzz Live Dashboard</h1>
    </div>
    """,
    unsafe_allow_html=True
)

    # Sidebar Navigation
    menu = ["Home", "Live Matches", "Top Stats", "SQL Queries", "CRUD Operations"]
    choice = st.sidebar.radio("📌 Navigation", menu)

    if choice == "Home":
        home.show()

    elif choice == "Live Matches":
        live_matches.show()

    elif choice == "Top Stats":
        top_stats.show()

    elif choice == "SQL Queries":
        sql_queries.show()

    elif choice == "CRUD Operations":
        crud_operations.show()

if __name__ == "__main__":
    main()
