# pages/crud_operations.py
import streamlit as st
import pandas as pd
import sqlite3


# --- Database Helper ---
def get_connection():
    return sqlite3.connect("cricket.db")   # single source for DB


def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            country TEXT,
            role TEXT,
            runs INTEGER DEFAULT 0,
            wickets INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()


# --- Main CRUD UI ---
def show():
    st.header("⚙️ Player Stats - CRUD Operations")

    menu = ["Add Player", "Update Player", "Delete Player", "View Players"]
    choice = st.sidebar.radio("📌 Select Operation", menu)

    # Ensure DB & table exist
    init_db()
    conn = get_connection()
    cursor = conn.cursor()

    # --- Add Player ---
    if choice == "Add Player":
        st.subheader("➕ Add New Player")

        name = st.text_input("Player Name")
        country = st.text_input("Country")
        role = st.selectbox("Playing Role", ["Batsman", "Bowler", "All-rounder", "Wicket-keeper"])
        runs = st.number_input("Runs", min_value=0, step=1)
        wickets = st.number_input("Wickets", min_value=0, step=1)

        if st.button("Add Player"):
            if name.strip() == "":
                st.warning("⚠️ Player name is required")
            else:
                cursor.execute(
                    "INSERT INTO players (name, country, role, runs, wickets) VALUES (?, ?, ?, ?, ?)",
                    (name, country, role, runs, wickets)
                )
                conn.commit()
                st.success(f"✅ {name} added successfully!")

    # --- Update Player ---
    elif choice == "Update Player":
        st.subheader("✏️ Update Player Stats")

        cursor.execute("SELECT id, name FROM players")
        players = cursor.fetchall()
        player_dict = {f"{pid} - {pname}": pid for pid, pname in players}

        if player_dict:
            selected = st.selectbox("Select Player", list(player_dict.keys()))
            player_id = player_dict[selected]

            # Pre-fill with current stats
            player_data = pd.read_sql_query(f"SELECT * FROM players WHERE id={player_id}", conn).iloc[0]

            new_runs = st.number_input("New Runs", min_value=0, step=1, value=int(player_data["runs"]))
            new_wickets = st.number_input("New Wickets", min_value=0, step=1, value=int(player_data["wickets"]))

            if st.button("Update Stats"):
                cursor.execute(
                    "UPDATE players SET runs=?, wickets=? WHERE id=?",
                    (new_runs, new_wickets, player_id)
                )
                conn.commit()
                st.success(f"✅ Stats updated for {selected}")
        else:
            st.info("No players found. Please add some players first.")

    # --- Delete Player ---
    elif choice == "Delete Player":
        st.subheader("🗑️ Delete Player")

        cursor.execute("SELECT id, name FROM players")
        players = cursor.fetchall()
        player_dict = {f"{pid} - {pname}": pid for pid, pname in players}

        if player_dict:
            selected = st.selectbox("Select Player to Delete", list(player_dict.keys()))
            player_id = player_dict[selected]

            if st.button("Delete Player"):
                cursor.execute("DELETE FROM players WHERE id=?", (player_id,))
                conn.commit()
                st.success(f"✅ Player {selected} deleted successfully!")
        else:
            st.info("No players available to delete.")

    # --- View Players ---
    elif choice == "View Players":
        st.subheader("📋 All Players")

        df = pd.read_sql_query("SELECT * FROM players", conn)
        if not df.empty:
            st.dataframe(df, use_container_width=True)
            st.download_button("⬇️ Download as CSV", df.to_csv(index=False), "players.csv", "text/csv")
        else:
            st.info("No players in the database yet.")

    conn.close()
