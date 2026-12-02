# CS2 Match Explorer

CS2 Match Explorer is a database-driven web app for exploring professional Counter-Strike 2 results. Find a tournament, open a match, and inspect a map scoreboard with player statistics from both teams. Built by Group 18 for HKU COMP3278, Introduction to Database Management Systems.

[Open the live demo](https://gwdsd1.github.io/COMP3278-Group18/?q=1) · [ER design](docs/ER_SCHEMA.md) · [Data guide](CS2_Data_Guide_ZH_EN.md)

## Explore the app

| Query | What it shows |
| --- | --- |
| Q1 · Find events | Tournaments that overlap a date range and meet a minimum prize pool |
| Q2 · Latest lineup | The players on a team's latest map with recorded statistics |
| Q3 · Event schedule | Stages, start times, matchups, and series scores |
| Q4 · Map results | Map order, round scores, and the winner on each map |
| Q5 · Head-to-head | Completed series, wins, and win rates for two teams |
| Q6 · Team map performance | Win rates by map, with a minimum number of maps played |
| Q7 · Event player leaderboard | K/D, assists, and round-weighted average damage per round (ADR) |
| Q8 · Teams without map records | Teams with no recorded games on a selected map during a period |
| Q9 · Map scoreboard | Both teams' player stats, including kills, deaths, assists, ADR, and rating |

To try the drill-down, run Q1 for **November 1–11, 2026** with a minimum prize pool of **USD 100,000**. Open **IEM Beijing 2026**, choose **View match** on the **The MongolZ vs MOUZ** grand final, and select **Inferno** to see the Q9 scoreboard.

## Run locally

Requires **Python 3.10 or later** and a browser. The Python app uses only the standard library. From the project root:

```sh
python -m pip install -r requirements.txt
python app/server.py
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/). The app runs offline and reads the supplied `database/app.db`. If the port is in use, start with `python app/server.py --port 8001`. Press `Ctrl+C` to stop the server. On systems where the Python command is `python3`, use it for both commands.

## Database and sources

The SQLite snapshot covers **17 selected 2026 events, 621 completed series, 1,437 played maps, and 14,370 player-map records**. The ER model has six entity sets and maps to eight tables. Each played map is identified by `(match_id, map_id)`. Each player performance row adds `player_id` and references that played map.

The Python app binds user inputs as parameters and runs read-only queries. All nine feature queries are in [app/queries.sql](app/queries.sql). The results snapshot draws on HLTV and CS2dave. Exact total damage is unknown. Q7 estimates it from published ADR and rounds played. See the [data guide](CS2_Data_Guide_ZH_EN.md) for event boundaries, field definitions, and source links.

### Rebuild the snapshot

After changing `schema.sql` or `seed.sql`, use the [SQLite command-line tools](https://www.sqlite.org/download.html) to rebuild from the project root:

```sh
sqlite3 -bail :memory: ".read database/build.sql"
```

On Windows PowerShell, use `.\sqlite3.exe -bail :memory: ".read database/build.sql"` if the executable is in the project directory. The builder checks foreign keys and writes `database/app.db` after the SQL succeeds. Run `python docs/verify_er_schema.py` in the source repository to check the database against the ER model.

## Source repository layout

| Path | Contents |
| --- | --- |
| `app/` | Local Python server, Q1–Q9 SQL, and stylesheet |
| `database/` | Schema, seed data, starter-kit build script, and SQLite snapshot |
| `docs/` | ER diagrams, schema mapping, and database verification script |
| `pages/` | Source and build script for the separate GitHub Pages demo |
