# pages/home.py
import streamlit as st

def show():
    # Page Title
    st.title("🏏 Cricbuzz Live Cricket Dashboard")

    # Overview Section
    st.header("📖 Project Overview")
    st.write(
        """
        Welcome to the **Cricbuzz Live Cricket Dashboard** 🎉  

        This project brings together **real-time cricket data** from the Cricbuzz REST API,  
        combines it with **database management**, and offers a fun, interactive way  
        to explore everything cricket — from live scores to player stats and series information.  

        🚀 Built with **Streamlit**, it provides:  
        - 🌐 Real-time API integration (Live Matches, Players, Series)  
        - 🖥️ Interactive multi-page dashboard with charts & tables  
        - 🗄️ SQL Database integration for persistent player records  
        - ⚙️ Admin panel with **CRUD operations** (Add / Update / Delete players)  
        - 🛠️ Custom SQL query execution for power users
        """
    )

    # Features Section
    st.header("✨ Key Features")
    st.markdown(
        """
        ✅ **Live Matches** – See real-time cricket updates.  
        ✅ **Player Stats** – Get detailed stats for your favorite players.  
        ✅ **Series Info** – Follow ongoing and upcoming cricket series.  
        ✅ **Admin Panel** – Manage player records with CRUD operations.  
        ✅ **SQL Playground** – Run custom queries on the database.  
        """
    )

    # About Section
    st.header("ℹ️ About the Project")
    st.write(
        """
        This dashboard is designed as a **full-stack data application**  
        that combines **API integration**, **data visualization**, and **database operations**.  

        It is database-agnostic – you can start with **SQLite** for simplicity,  
        or scale up to **PostgreSQL / MySQL** in production environments.  

        The project demonstrates how **sports data** can be integrated,  
        analyzed, and managed interactively in a single app.  
        """
    )

    st.success("💡 Tip: Use the sidebar to explore different sections of the app!")

