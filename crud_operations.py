import streamlit as st
import sqlite3

# DB connection
conn = sqlite3.connect("cricbuzz.db")
cur = conn.cursor()

st.title("⚡ CRUD Operations - Players")

# --- CREATE ---
with st.form("add_player"):
    st.subheader("➕ Add New Player")
    name = st.text_input("Full Name")
    country = st.text_input("Country")
    role = st.selectbox("Role", ["Batsman", "Bowler", "All-rounder", "Wicket-keeper"])
    batting_style = st.text_input("Batting Style")
    bowling_style = st.text_input("Bowling Style")
    submitted = st.form_submit_button("Add Player")
    if submitted:
        cur.execute("""
            INSERT INTO players (full_name, country, role, batting_style, bowling_style)
            VALUES (?, ?, ?, ?, ?)
        """, (name, country, role, batting_style, bowling_style))
        conn.commit()
        st.success(f"✅ Player {name} added successfully!")

# --- READ ---
st.subheader("📋 Player List")
players = cur.execute("SELECT player_id, full_name, country, role FROM players").fetchall()
st.dataframe(players)

# --- UPDATE ---
st.subheader("✏️ Update Player")
player_ids = [row[0] for row in players]
player_to_edit = st.selectbox("Select Player ID", player_ids)
new_role = st.selectbox("New Role", ["Batsman", "Bowler", "All-rounder", "Wicket-keeper"])
if st.button("Update Role"):
    cur.execute("UPDATE players SET role = ? WHERE player_id = ?", (new_role, player_to_edit))
    conn.commit()
    st.success("✅ Player updated successfully!")

# --- DELETE ---
st.subheader("🗑️ Delete Player")
player_to_delete = st.selectbox("Select Player ID to Delete", player_ids, key="delete")
if st.button("Delete Player"):
    cur.execute("DELETE FROM players WHERE player_id = ?", (player_to_delete,))
    conn.commit()
    st.warning("⚠️ Player deleted!")
