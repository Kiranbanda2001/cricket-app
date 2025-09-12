import streamlit as st
from utils.db_connection import init_db

import sys, os
sys.path.append(os.path.dirname(E:\cricbuzz_livestats\pages))

def main():
    # Initialize database
    init_db()

    st.set_page_config(
        page_title="🏏 Cricbuzz Live Dashboard",
        layout="wide"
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
