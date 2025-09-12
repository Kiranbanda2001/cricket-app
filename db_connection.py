import sqlite3, os, requests
from datetime import datetime

# -------------------------
# DB Connection
# -------------------------
def get_connection():
    db_path = os.path.abspath("E:/cricbuzz_livestats/cricket.db")
    print("✅ Using database at:", db_path)
    return sqlite3.connect(db_path)

# -------------------------
# Initialize Tables
# -------------------------
def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS players (
        player_id INTEGER PRIMARY KEY,
        name TEXT,
        role TEXT,
        batting_style TEXT,
        bowling_style TEXT,
        country TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS matches (
        match_id INTEGER PRIMARY KEY,
        description TEXT,
        team1 TEXT,
        team2 TEXT,
        venue TEXT,
        city TEXT,
        venue_capacity INTEGER,
        start_date TEXT,
        status TEXT,
        winner TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS batting_stats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        match_id INTEGER,
        player_id INTEGER,
        runs INTEGER,
        balls INTEGER,
        fours INTEGER,
        sixes INTEGER,
        strike_rate REAL,
        FOREIGN KEY (match_id) REFERENCES matches(match_id),
        FOREIGN KEY (player_id) REFERENCES players(player_id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS bowling_stats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        match_id INTEGER,
        player_id INTEGER,
        overs REAL,
        maidens INTEGER,
        runs INTEGER,
        wickets INTEGER,
        economy REAL,
        FOREIGN KEY (match_id) REFERENCES matches(match_id),
        FOREIGN KEY (player_id) REFERENCES players(player_id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS player_stats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        player_id INTEGER,
        format TEXT,
        matches INTEGER,
        innings INTEGER,
        runs INTEGER,
        batting_avg REAL,
        strike_rate REAL,
        centuries INTEGER,
        fifties INTEGER,
        wickets INTEGER,
        bowling_avg REAL,
        economy REAL,
        FOREIGN KEY (player_id) REFERENCES players(player_id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS series (
        series_id INTEGER PRIMARY KEY,
        name TEXT,
        start_date TEXT,
        end_date TEXT,
        type TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS partnerships (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        match_id INTEGER,
        batsman1 TEXT,
        batsman2 TEXT,
        partnership_runs INTEGER,
        innings INTEGER,
        FOREIGN KEY(match_id) REFERENCES matches(match_id)
    )
    """)

    conn.commit()
    conn.close()
    print("✅ All tables created successfully")

# -------------------------
# Add venue_capacity column (if not exists)
# -------------------------
def add_venue_capacity_column():
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("ALTER TABLE matches ADD COLUMN venue_capacity INTEGER")
        print("✅ venue_capacity column added to matches table")
    except sqlite3.OperationalError:
        print("ℹ️ venue_capacity column already exists")
    conn.commit()
    conn.close()

# -------------------------
# API Config
# -------------------------
BASE_URL = "https://cricbuzz-cricket.p.rapidapi.com"
HEADERS = {
    "x-rapidapi-host": "cricbuzz-cricket.p.rapidapi.com",
    "x-rapidapi-key": "67e277c289msh8d5cc9c18787256p1b027fjsnad69f0ac51a0"  # Replace with your key
}

# -------------------------
# Helper: Normalize date
# -------------------------
from datetime import datetime

def normalize_date(ts):
    if not ts:
        return None
    try:
        # If ts is a timestamp in milliseconds
        return datetime.utcfromtimestamp(int(ts) / 1000).strftime("%Y-%m-%d")
    except Exception:
        try:
            # If ts is already a date string
            return str(ts)[:10]
        except Exception:
            return None


# -------------------------
# Save Players
# -------------------------
def save_players_to_db(team_id, country):
    url = f"{BASE_URL}/teams/v1/{team_id}/players"
    r = requests.get(url, headers=HEADERS)
    if r.status_code != 200: return
    data = r.json()
    conn = get_connection()
    cursor = conn.cursor()
    inserted = 0
    for p in data.get("player", []):
        if "id" not in p: continue
        cursor.execute("""
            INSERT OR REPLACE INTO players
            (player_id, name, role, batting_style, bowling_style, country)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (int(p["id"]), p.get("name"), None, p.get("battingStyle"),
              p.get("bowlingStyle"), country))
        inserted += 1
    conn.commit()
    conn.close()
    print(f"✅ {inserted} players saved for {country}")

# -------------------------
# Save Series
# -------------------------
def save_series_to_db():
    url = f"{BASE_URL}/series/v1/international"
    r = requests.get(url, headers=HEADERS)
    if r.status_code != 200: return
    data = r.json()
    conn = get_connection()
    cursor = conn.cursor()
    inserted = 0
    for s in data.get("seriesMapProto", []):
        for series in s.get("series", []):
            cursor.execute("""
                INSERT OR REPLACE INTO series
                (series_id, name, start_date, end_date, type)
                VALUES (?, ?, ?, ?, ?)
            """, (series.get("id"), series.get("name"),
                  normalize_date(series.get("startDt")),
                  normalize_date(series.get("endDt")),
                  series.get("type")))
            inserted += 1
    conn.commit()
    conn.close()
    print(f"✅ Series saved ({inserted} rows)")

# -------------------------
# Save Matches
# -------------------------
def save_matches_to_db():
    url = f"{BASE_URL}/matches/v1/recent"
    r = requests.get(url, headers=HEADERS)
    if r.status_code != 200: 
        print("⚠️ Failed to fetch matches")
        return
    data = r.json()

    conn = get_connection()
    cursor = conn.cursor()

    for type_match in data.get("typeMatches", []):
        for series in type_match.get("seriesMatches", []):
            if "seriesAdWrapper" in series:
                matches = series["seriesAdWrapper"].get("matches", [])
                for m in matches:
                    info = m.get("matchInfo", {})
                    venue = info.get("venueInfo", {})

                    # Ensure capacity is an integer (default to 0 if missing)
                    capacity = venue.get("capacity") or 0
                    if isinstance(capacity, str):
                        capacity = int(capacity.replace(',', ''))

                    cursor.execute("""
                        INSERT OR REPLACE INTO matches
                        (match_id, description, team1, team2, venue, city, venue_capacity, start_date, status, winner)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        info.get("matchId"),
                        info.get("matchDesc"),
                        info.get("team1", {}).get("teamName"),
                        info.get("team2", {}).get("teamName"),
                        venue.get("ground"),
                        venue.get("city"),
                        capacity,
                        normalize_date(info.get("startDate")),
                        info.get("status"),
                        info.get("status") if "won" in info.get("status", "").lower() else None
                    ))

    conn.commit()
    conn.close()
    print("✅ Matches saved with venue capacity")


# -------------------------
# Save Match Stats
# -------------------------
def save_match_stats(match_id):
    url = f"{BASE_URL}/mcenter/v1/{match_id}/scard"
    r = requests.get(url, headers=HEADERS)
    if r.status_code != 200: return
    data = r.json()
    conn = get_connection()
    cursor = conn.cursor()

    for innings in data.get("scoreCard", []):
        # Batting
        for bat in innings.get("batTeamDetails", {}).get("batsmenData", {}).values():
            cursor.execute("""
                INSERT INTO batting_stats
                (match_id, player_id, runs, balls, fours, sixes, strike_rate)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (match_id, bat.get("batId"), bat.get("runs"), bat.get("balls"),
                  bat.get("fours"), bat.get("sixes"), bat.get("strikeRate")))

        # Bowling
        for bowl in innings.get("bowlTeamDetails", {}).get("bowlersData", {}).values():
            cursor.execute("""
                INSERT INTO bowling_stats
                (match_id, player_id, overs, maidens, runs, wickets, economy)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (match_id, bowl.get("bowlId"), bowl.get("overs"), bowl.get("maidens"),
                  bowl.get("runs"), bowl.get("wickets"), bowl.get("economy")))

        # Partnerships
        for p in innings.get("partnerships", []):
            cursor.execute("""
                INSERT INTO partnerships
                (match_id, batsman1, batsman2, partnership_runs, innings)
                VALUES (?, ?, ?, ?, ?)
            """, (match_id, p.get("batsman1"), p.get("batsman2"),
                  p.get("runs"), innings.get("inningNumber")))

    conn.commit()
    conn.close()
    print(f"✅ Stats saved for match {match_id}")

# -------------------------
# Save Player Stats
# -------------------------
def save_player_stats_to_db(player_id):
    conn = get_connection()
    cursor = conn.cursor()

    url = f"https://cricbuzz-cricket.p.rapidapi.com/stats/v1/player/{player_id}"
    resp = requests.get(url, headers=HEADERS)
    data = resp.json()

    # get player name from players table
    cursor.execute("SELECT name FROM players WHERE player_id=?", (player_id,))
    row = cursor.fetchone()
    player_name = row[0] if row else str(player_id)

    if "career" not in data:
        print(f"ℹ️ No stats found for {player_name} ({player_id})")
        return

    for career in data["career"]:
        fmt = career.get("type")
        batting = career.get("batting", {})
        bowling = career.get("bowling", {})

        cursor.execute("""
            INSERT OR REPLACE INTO player_stats
            (player_id, player_name, format, matches, innings, runs, batting_avg,
             strike_rate, centuries, fifties, wickets, bowling_avg, economy)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            player_id,
            player_name,
            fmt,
            batting.get("Mat") or 0,
            batting.get("Inns") or 0,
            batting.get("Runs") or 0,
            float(batting.get("Avg") or 0),
            float(batting.get("SR") or 0),
            int(batting.get("100") or 0),
            int(batting.get("50") or 0),
            bowling.get("Wkts") or 0,
            float(bowling.get("Avg") or 0),
            float(bowling.get("Econ") or 0),
        ))

    conn.commit()
    conn.close()
    print(f"✅ Stats saved for {player_name} ({player_id})")



# -------------------------
# Example Run
# -------------------------
if __name__ == "__main__":
    init_db()
    add_venue_capacity_column()  # add column if not exists
    save_players_to_db(team_id=2, country="India")
    save_series_to_db()
    save_matches_to_db()

    conn = get_connection()
    cursor = conn.cursor()
    player_ids = [row[0] for row in cursor.execute("SELECT player_id FROM players").fetchall()]
    conn.close()

    for pid in player_ids[:5]:
        save_player_stats_to_db(pid)

    save_match_stats(match_id=76000)
