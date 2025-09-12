import streamlit as st
from pages import home, live_matches, top_stats, sql_queries, crud_operations
from utils.db_connection import init_db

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
