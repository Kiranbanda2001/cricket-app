# pages/03_SQL_Queries.py
import streamlit as st
import pandas as pd
from src.db import run_query  # your helper that returns list[dict]

st.title("🧠 SQL Queries & Analytics")
st.caption("Pick a question, optionally tweak parameters, and run it. Results appear below.")

# ---------- Query registry ----------
QUESTIONS = [
    ("Q1 · Players from India", "Find all players who represent India."),
    ("Q2 · Matches in last N days", "Matches played in the recent window."),
    ("Q3 · Top 10 ODI run scorers", "Player, runs, avg, 100s (ODI)."),
    ("Q4 · Venues capacity > 50k", "Biggest stadiums first."),
    ("Q5 · Team wins count", "Wins per team, most first."),
    ("Q6 · Players by role", "Role distribution."),
    ("Q7 · Highest individual by format", "Test/ODI/T20I highest score."),
    ("Q8 · Series started in year", "Series meta for a year."),
    ("Q9 · All-rounders threshold", "1000+ runs & 50+ wkts."),
    ("Q10 · Last 20 completed matches", "Winner, margin, venue."),
    ("Q11 · Player cross-format compare", "Runs by format + overall avg."),
    ("Q12 · Home vs Away wins", "Team wins split by venue country"),
    # Add the rest here as you implement:
    ("Q13 · 100+ partnerships (adjacent positions)", "Partnerships ≥100."),
    ("Q14 · Bowling at venues (>=3 matches)", "Economy, wickets, matches."),
    ("Q15 · Clutch performance (close finishes)", "Avg runs in close games."),
    ("Q16 · Yearly trends since 2020", "Avg runs & SR per year."),
    ("Q17 · Toss impact", "Win% when winning toss by decision."),
    ("Q18 · Most economical in LOI", "Economy & wickets (filters)."),
    ("Q19 · Consistency (std dev of runs)", "Since 2022, ≥10 balls/inn."),
    ("Q20 · Matches & averages by format", "Only total ≥20 matches."),
    ("Q21 · Composite ranking", "Weighted Bat/Bowl/Field score."),
    ("Q22 · H2H analysis (3 yrs)", "Wins, margins, batting-first."),
    ("Q23 · Recent form (last 10)", "Avg(5) vs Avg(10), 50s, trend."),
    ("Q24 · Partnerships quality", "Avg, >50 count, best, success%."),
    ("Q25 · Time-series evolution", "Quarterly runs & SR trajectory."),
]

qid = st.selectbox("Select a query", options=[q[0] for q in QUESTIONS], index=0)
st.write("**About:**", QUESTIONS[[q[0] for q in QUESTIONS].index(qid)][1])

# ---------- Parameter widgets (shown only for queries that need them) ----------
params = {}
if qid.startswith("Q2"):
    params["days"] = st.number_input("Last N days", min_value=1, max_value=3650, value=30)
if qid.startswith("Q3"):
    st.info("Scope: ODI only (match_type='ODI')")
if qid.startswith("Q8"):
    params["year"] = st.number_input("Year", min_value=2000, max_value=2100, value=2024)
if qid.startswith("Q9"):
    c1, c2 = st.columns(2)
    params["min_runs"] = c1.number_input("Min runs", 0, 100000, 1000)
    params["min_wkts"] = c2.number_input("Min wickets", 0, 1000, 50)
if qid.startswith("Q12"):
    st.caption("Determines Home/Away by matching team country with venue country.")

# ---------- SQL builders (MySQL 8+) ----------
def build_sql(qid:str, p:dict) -> str:
    # Q1
    if qid.startswith("Q1"):
        return """
        SELECT p.full_name, p.role AS playing_role, p.batting_style, p.bowling_style
        FROM players p
        WHERE p.country = 'India'
        ORDER BY p.full_name;
        """
    # Q2
    if qid.startswith("Q2"):
        return f"""
        SELECT m.match_desc, t1.team_name AS team1, t2.team_name AS team2,
               v.venue_name, v.city, m.match_date
        FROM matches m
        JOIN teams t1 ON m.team1_id = t1.team_id
        JOIN teams t2 ON m.team2_id = t2.team_id
        JOIN venues v ON m.venue_id = v.venue_id
        WHERE m.match_date >= DATE_SUB(CURDATE(), INTERVAL {int(p['days'])} DAY)
        ORDER BY m.match_date DESC;
        """
    # Q3
    if qid.startswith("Q3"):
        return """
        SELECT p.full_name AS player, 
               SUM(b.runs) AS total_runs,
               ROUND(AVG(NULLIF(b.runs,0)), 2) AS batting_average,   -- crude; replace with proper dismissal-based avg if you track outs
               SUM(CASE WHEN b.runs >= 100 THEN 1 ELSE 0 END) AS centuries
        FROM batting_innings b
        JOIN matches m ON b.match_id = m.match_id
        JOIN players p ON b.player_id = p.player_id
        WHERE m.match_type = 'ODI'
        GROUP BY p.player_id, p.full_name
        ORDER BY total_runs DESC
        LIMIT 10;
        """
    # Q4
    if qid.startswith("Q4"):
        return """
        SELECT v.venue_name, v.city, v.country, v.capacity
        FROM venues v
        WHERE v.capacity > 50000
        ORDER BY v.capacity DESC;
        """
    # Q5
    if qid.startswith("Q5"):
        return """
        SELECT t.team_name, COUNT(*) AS wins
        FROM matches m
        JOIN teams t ON m.winner_team_id = t.team_id
        GROUP BY t.team_id, t.team_name
        ORDER BY wins DESC;
        """
    # Q6
    if qid.startswith("Q6"):
        return """
        SELECT p.role AS playing_role, COUNT(*) AS players_count
        FROM players p
        GROUP BY p.role
        ORDER BY players_count DESC;
        """
    # Q7
    if qid.startswith("Q7"):
        return """
        WITH best AS (
          SELECT m.match_type,
                 MAX(b.runs) AS max_runs
          FROM batting_innings b
          JOIN matches m ON b.match_id = m.match_id
          WHERE m.match_type IN ('Test','ODI','T20I')
          GROUP BY m.match_type
        )
        SELECT match_type AS format, max_runs AS highest_score
        FROM best
        ORDER BY FIELD(format,'Test','ODI','T20I');
        """
    # Q8
    if qid.startswith("Q8"):
        return f"""
        SELECT s.series_name, s.host_country, s.match_type, s.start_date, s.total_matches
        FROM series s
        WHERE YEAR(s.start_date) = {int(p['year'])}
        ORDER BY s.start_date DESC;
        """
    # Q9
    if qid.startswith("Q9"):
        return f"""
        SELECT p.full_name AS player, fmt, SUM(runs) AS total_runs, SUM(wickets) AS total_wickets
        FROM (
          SELECT p.player_id, p.full_name, m.match_type AS fmt, b.runs, 0 AS wickets
          FROM batting_innings b
          JOIN matches m ON b.match_id = m.match_id
          JOIN players p ON p.player_id = b.player_id
          UNION ALL
          SELECT p.player_id, p.full_name, m.match_type AS fmt, 0 AS runs, w.wickets
          FROM bowling_innings w
          JOIN matches m ON w.match_id = m.match_id
          JOIN players p ON p.player_id = w.player_id
        ) x
        GROUP BY player, fmt
        HAVING SUM(runs) > {int(p['min_runs'])} AND SUM(wickets) > {int(p['min_wkts'])}
        ORDER BY SUM(runs) DESC, SUM(wickets) DESC;
        """
    # Q10
    if qid.startswith("Q10"):
        return """
        SELECT m.match_desc, t1.team_name AS team1, t2.team_name AS team2,
               tw.team_name AS winner, m.victory_margin, m.victory_type,
               v.venue_name
        FROM matches m
        JOIN teams t1 ON m.team1_id = t1.team_id
        JOIN teams t2 ON m.team2_id = t2.team_id
        LEFT JOIN teams tw ON m.winner_team_id = tw.team_id
        JOIN venues v ON m.venue_id = v.venue_id
        WHERE m.status = 'Completed'
        ORDER BY m.match_date DESC
        LIMIT 20;
        """
    # Q11
    if qid.startswith("Q11"):
        return """
        WITH runs_by_fmt AS (
          SELECT p.player_id, p.full_name,
                 SUM(CASE WHEN m.match_type='Test' THEN b.runs ELSE 0 END) AS test_runs,
                 SUM(CASE WHEN m.match_type='ODI' THEN b.runs ELSE 0 END)  AS odi_runs,
                 SUM(CASE WHEN m.match_type='T20I' THEN b.runs ELSE 0 END) AS t20i_runs,
                 AVG(NULLIF(b.runs,0)) AS crude_avg  -- replace with dismissal-aware avg if you track outs
          FROM batting_innings b
          JOIN matches m ON b.match_id = m.match_id
          JOIN players p ON p.player_id = b.player_id
          GROUP BY p.player_id, p.full_name
        ),
        fmt_count AS (
          SELECT p.player_id, COUNT(DISTINCT m.match_type) AS formats_played
          FROM batting_innings b
          JOIN matches m ON b.match_id = m.match_id
          JOIN players p ON p.player_id = b.player_id
          GROUP BY p.player_id
        )
        SELECT rbf.full_name, rbf.test_runs, rbf.odi_runs, rbf.t20i_runs, ROUND(rbf.crude_avg,2) AS overall_bat_avg
        FROM runs_by_fmt rbf
        JOIN fmt_count fc ON rbf.player_id = fc.player_id
        WHERE fc.formats_played >= 2
        ORDER BY overall_bat_avg DESC;
        """
    # Q12
    if qid.startswith("Q12"):
        return """
        SELECT t.team_name,
               SUM(CASE WHEN v.country = t.country AND m.winner_team_id = t.team_id THEN 1 ELSE 0 END) AS home_wins,
               SUM(CASE WHEN v.country <> t.country AND m.winner_team_id = t.team_id THEN 1 ELSE 0 END) AS away_wins
        FROM matches m
        JOIN teams t ON t.team_id IN (m.team1_id, m.team2_id)
        JOIN venues v ON m.venue_id = v.venue_id
        GROUP BY t.team_id, t.team_name
        ORDER BY (home_wins + away_wins) DESC;
        """
    # Placeholders for Q13–Q25: fill later following the patterns below
    return "SELECT 'Not implemented yet' AS info;"

sql = build_sql(qid, params)

# ---------- Run ----------
if st.button("Run Query"):
    try:
        rows = run_query(sql)
        df = pd.DataFrame(rows)
        if df.empty:
            st.warning("No rows returned.")
        else:
            st.dataframe(df, use_container_width=True)
            st.download_button("⬇️ Download CSV", data=df.to_csv(index=False).encode("utf-8"),
                               file_name=f"{qid.split('·')[0].strip().lower()}_result.csv",
                               mime="text/csv")
    except Exception as e:
        st.error(f"Error running query:\n{e}")
        st.code(sql, language="sql")

with st.expander("🧰 View SQL"):
    st.code(sql, language="sql")

st.caption("Tip: Index common filters/joins: matches(match_date, match_type, winner_team_id, venue_id), batting_innings(player_id, match_id), bowling_innings(player_id, match_id), venues(country), players(country, role).")
