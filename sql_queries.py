# pages/sql_queries.py
import streamlit as st
import pandas as pd


import sqlite3
import os

# Change this path if using PostgreSQL/MySQL
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "cricket.db")

def get_connection():
    """
    Returns a connection to the SQLite database.
    Replace this with PostgreSQL/MySQL connection if needed.
    """
    conn = sqlite3.connect(DB_PATH)
    return conn


def run_query(query, columns):
    try:
        conn = get_connection()
        df = pd.read_sql_query(query, conn)
        conn.close()
        if not df.empty:
            st.dataframe(df)
        else:
            st.info("No results returned.")
    except Exception as e:
        st.error(f"⚠️ Error: {e}")


def show():
    st.header("🛠️ SQL Query Interface & Analytics")

    # Section 1: Custom SQL Query Execution
    st.subheader("📌 Run Your Own SQL Query")
    query = st.text_area("Enter SQL query here:")

    if st.button("Execute Query"):
        if query.strip() == "":
            st.warning("⚠️ Please enter a SQL query.")
        else:
            run_query(query, [])

    st.markdown("---")

    # Section 2: Pre-Built Analytics (Beginner → Advanced)
    st.subheader("📊 Pre-Built Cricket Queries")

    query_groups = {
    "Beginner Level": {
        "Q1. Players from India":
            "SELECT name, batting_style, bowling_style FROM players WHERE country = 'India';",

        "Q2. Matches in Last 30 Days":
            "SELECT description, team1, team2, venue || ', ' || city AS venue_location, start_date AS match_date "
            "FROM matches WHERE date(start_date) >= date('now','-30 day') "
            "ORDER BY date(start_date) DESC;",

        "Q3. Top 10 ODI Run Scorers":
            "SELECT player_name, runs AS total_runs, batting_avg, centuries "
            "FROM player_stats WHERE format = 'ODI' "
            "ORDER BY runs DESC LIMIT 10;",

        "Q4. Venues with Capacity > 50000":
            "SELECT venue AS venue_name, city, COUNT(*) AS matches_played "
            "FROM matches "
            " WHERE venue IS NOT NULL "
            "GROUP BY venue, city "
            " ORDER BY matches_played DESC;",


        "Q5. Matches Won by Each Team":
            "SELECT winner AS team, COUNT(*) AS total_wins "
            "FROM matches WHERE winner IS NOT NULL GROUP BY winner ORDER BY total_wins DESC;",

        "Q6. Player Roles Count":
            "SELECT role, COUNT(*) as total_players FROM players GROUP BY role;",

        "Q7. Highest Batting Score per Format":
        "SELECT format, MAX(runs) AS highest_runs FROM player_stats GROUP BY format;",

        "Q8. Series Started in 2024":
        "SELECT name AS series_name, type AS match_type, start_date, end_date "
        "FROM series WHERE strftime('%Y', start_date) = '2024';",

    },

    "Intermediate Level": {
        "Q9. All-Rounders (1000+ runs & 50+ wickets)":
            "SELECT player_name, runs AS total_runs, wickets AS total_wickets, format "
            "FROM player_stats WHERE runs > 1000 AND wickets > 50;",

        "Q10. Last 20 Completed Matches":
            "SELECT description, team1, team2, winner, victory_margin, victory_type, venue "
            "FROM matches "
            "WHERE status IS NOT NULL "
            "ORDER BY date(start_date) DESC LIMIT 20;",

        "Q11. Player Performance Across Formats":
            "SELECT player_name, "
            "SUM(CASE WHEN format='Test' THEN runs ELSE 0 END) AS test_runs, "
            "SUM(CASE WHEN format='ODI' THEN runs ELSE 0 END) AS odi_runs, "
            "SUM(CASE WHEN format='T20I' THEN runs ELSE 0 END) AS t20_runs, "
            "AVG(batting_avg) AS overall_avg "
            "FROM player_stats GROUP BY player_name HAVING COUNT(DISTINCT format) >= 2;",

        "Q12. Team Home vs Away Performance":
            "SELECT team1 AS team_name, "
            "SUM(CASE WHEN country = venue THEN 1 ELSE 0 END) AS home_matches, "
            "SUM(CASE WHEN country != venue THEN 1 ELSE 0 END) AS away_matches "
            "FROM matches GROUP BY team1;",

        "Q13. Partnerships of 100+ Runs":
            "SELECT batsman1, batsman2, partnership_runs, innings "
            "FROM partnerships WHERE partnership_runs >= 100;",

        "Q14. Bowling Performance at Venues":
            "SELECT bowler_name, venue, AVG(economy) AS avg_economy, SUM(wickets) AS total_wickets, COUNT(match_id) AS matches_played "
            "FROM bowling_stats JOIN matches USING(match_id) "
            "GROUP BY bowler_name, venue HAVING COUNT(match_id) >= 3;",

        "Q15. Players in Close Matches":
            "SELECT player_name, AVG(runs) AS avg_runs, COUNT(match_id) AS matches_played, "
            "SUM(CASE WHEN team1 = winner OR team2 = winner THEN 1 ELSE 0 END) AS wins "
            "FROM batting_stats JOIN matches USING(match_id) "
            "WHERE (victory_type = 'runs' AND CAST(victory_margin AS INTEGER) < 50) "
            "OR (victory_type = 'wickets' AND CAST(victory_margin AS INTEGER) < 5) "
            "GROUP BY player_name;",

        "Q16. Yearly Batting Trends since 2020":
            "SELECT player_name, strftime('%Y', start_date) AS year, "
            "AVG(runs) AS avg_runs, AVG(strike_rate) AS avg_sr "
            "FROM batting_stats JOIN matches USING(match_id) "
            "WHERE strftime('%Y', start_date) >= '2020' "
            "GROUP BY player_name, year "
            "HAVING COUNT(match_id) >= 5;"

    },

    "Advanced Level": {
        "Q17. Toss Impact on Winning":
            "SELECT toss_decision, ROUND(100.0 * SUM(CASE WHEN toss_winner = winner THEN 1 ELSE 0 END)/COUNT(*), 2) AS win_pct "
            "FROM matches GROUP BY toss_decision;",

        "Q18. Economical Bowlers (ODI & T20)":
            "SELECT bowler_name, AVG(economy) AS economy_rate, SUM(wickets) AS total_wickets "
            "FROM bowling_stats WHERE format IN ('ODI','T20I') "
            "GROUP BY bowler_name HAVING COUNT(match_id) >= 10;",

        "Q19. Consistent Batsmen (since 2022)":
            "SELECT player_name, AVG(runs) AS avg_runs, "
            "ROUND(SQRT(AVG(runs * runs) - AVG(runs) * AVG(runs)),2) AS run_std "
            "FROM batting_stats JOIN matches USING(match_id) "
            "WHERE date(start_date) >= '2022-01-01' "
            "GROUP BY player_name HAVING AVG(balls_faced) >= 10;",

        "Q20. Matches Played & Batting Avg by Format":
            "SELECT player_name, "
            "SUM(CASE WHEN format='Test' THEN matches ELSE 0 END) AS tests, "
            "SUM(CASE WHEN format='ODI' THEN matches ELSE 0 END) AS odis, "
            "SUM(CASE WHEN format='T20I' THEN matches ELSE 0 END) AS t20s, "
            "AVG(batting_avg) AS avg "
            "FROM player_stats GROUP BY player_name HAVING SUM(matches) >= 20;",

        "Q21. Player Performance Ranking":
            "SELECT player_name, "
            "((runs*0.01)+(batting_avg*0.5)+(strike_rate*0.3)) + "
            "((wickets*2)+((50-bowling_avg)*0.5)+((6-economy)*2)) + "
            "((catches*3)+(stumpings*5)) AS score "
            "FROM player_stats ORDER BY score DESC LIMIT 20;",

        "Q22. Head-to-Head Team Analysis":
            "SELECT team1, team2, COUNT(*) AS total_matches, "
            "SUM(CASE WHEN winner=team1 THEN 1 ELSE 0 END) AS team1_wins, "
            "SUM(CASE WHEN winner=team2 THEN 1 ELSE 0 END) AS team2_wins "
            "FROM matches WHERE date(start_date) >= date('now','-3 year') "
            "GROUP BY team1, team2 HAVING COUNT(*) >= 5;",

        "Q23. Recent Player Form":
            "SELECT player_name, "
            "AVG(CASE WHEN rn<=5 THEN runs END) AS avg_last5, "
            "AVG(runs) AS avg_last10, "
            "SUM(CASE WHEN runs>=50 THEN 1 ELSE 0 END) AS fifties "
            "FROM (SELECT player_name, runs, ROW_NUMBER() OVER(PARTITION BY player_name ORDER BY match_id DESC) AS rn FROM batting_stats) "
            "WHERE rn<=10 GROUP BY player_name;",

        "Q24. Best Batting Partnerships":
            "SELECT batsman1, batsman2, AVG(partnership_runs) AS avg_partnership, "
            "SUM(CASE WHEN partnership_runs>=50 THEN 1 ELSE 0 END) AS fifty_plus, "
            "MAX(partnership_runs) AS highest, "
            "(100.0*SUM(CASE WHEN partnership_runs>=50 THEN 1 ELSE 0 END)/COUNT(*)) AS success_rate "
            "FROM partnerships GROUP BY batsman1, batsman2 HAVING COUNT(*)>=5 "
            "ORDER BY success_rate DESC;",

        "Q25. Player Career Trajectory (Time-Series)":
            "SELECT player_name, strftime('%Y-%m', start_date) AS month, "
            "AVG(runs) AS avg_runs, AVG(strike_rate) AS avg_sr "
            "FROM batting_stats JOIN matches USING(match_id) "
            "GROUP BY player_name, month HAVING COUNT(match_id) >= 3;"
    }
}


    # Dropdown to pick a query
    level = st.selectbox("📂 Select Query Level", list(query_groups.keys()))
    q_name = st.selectbox("🔍 Select a Query", list(query_groups[level].keys()))

    if st.button("Run Selected Query"):
        sql = query_groups[level][q_name]
        run_query(sql, [])
