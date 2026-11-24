"""Check the ER mapping against schema.sql and the delivered SQLite snapshot."""

from collections import defaultdict
from contextlib import closing
from pathlib import Path
import sqlite3


PROJECT = Path(__file__).resolve().parents[1]
PRIMARY_KEYS = {
    "events": ("event_id",), "stages": ("stage_id",), "teams": ("team_id",),
    "players": ("player_id",), "matches": ("match_id",), "maps": ("map_id",),
    "match_maps": ("match_id", "map_id"),
    "player_map_stats": ("match_id", "map_id", "player_id"),
}
FOREIGN_KEYS = {
    ("stages", ("event_id",), "events", ("event_id",)),
    ("players", ("current_team_id",), "teams", ("team_id",)),
    ("players", ("last_observed_team_id",), "teams", ("team_id",)),
    ("matches", ("stage_id",), "stages", ("stage_id",)),
    ("matches", ("team1_id",), "teams", ("team_id",)),
    ("matches", ("team2_id",), "teams", ("team_id",)),
    ("match_maps", ("match_id",), "matches", ("match_id",)),
    ("match_maps", ("map_id",), "maps", ("map_id",)),
    ("player_map_stats", ("match_id", "map_id"), "match_maps", ("match_id", "map_id")),
    ("player_map_stats", ("player_id",), "players", ("player_id",)),
    ("player_map_stats", ("team_id",), "teams", ("team_id",)),
}
UNIQUE_KEYS = {
    ("events", ("name",)), ("teams", ("name",)),
    ("maps", ("name",)), ("maps", ("code",)), ("matches", ("hltv_match_id",)),
    ("stages", ("event_id", "name")), ("stages", ("event_id", "display_order")),
    ("match_maps", ("match_id", "map_order")),
}
# Columns storing relationship endpoints, and their SQL nullability.
ENDPOINTS = {
    ("stages", "event_id"): True, ("matches", "stage_id"): True,
    ("matches", "team1_id"): True, ("matches", "team2_id"): True,
    ("players", "current_team_id"): False, ("players", "last_observed_team_id"): True,
    ("match_maps", "match_id"): True, ("match_maps", "map_id"): True,
    ("player_map_stats", "match_id"): True, ("player_map_stats", "map_id"): True,
    ("player_map_stats", "player_id"): True, ("player_map_stats", "team_id"): True,
}
DATA_CHECKS = {
    "two different teams in every match": """
        SELECT COUNT(*) FROM matches WHERE team1_id = team2_id
    """,
    "historical team belongs to that match": """
        SELECT COUNT(*) FROM player_map_stats p JOIN matches m USING (match_id)
        WHERE p.team_id NOT IN (m.team1_id, m.team2_id)
    """,
    "every played map has ten players on two teams": """
        SELECT COUNT(*) FROM (
            SELECT mm.match_id, mm.map_id
            FROM match_maps mm LEFT JOIN player_map_stats p USING (match_id, map_id)
            GROUP BY mm.match_id, mm.map_id
            HAVING COUNT(p.player_id) <> 10 OR COUNT(DISTINCT p.team_id) <> 2
        )
    """,
    "five players per team on each played map": """
        SELECT COUNT(*) FROM (
            SELECT match_id, map_id, team_id FROM player_map_stats
            GROUP BY match_id, map_id, team_id HAVING COUNT(*) <> 5
        )
    """,
    "player round totals match map scores": """
        SELECT COUNT(*) FROM player_map_stats p JOIN match_maps mm USING (match_id, map_id)
        WHERE p.rounds_played <> mm.team1_rounds + mm.team2_rounds
    """,
    "all completed series have consistent map scores": """
        SELECT COUNT(*) FROM match_results
        WHERE status = 'completed' AND map_coverage <> 'complete'
    """,
}


def verify_structure(db):
    tables = {r[0] for r in db.execute("SELECT name FROM sqlite_schema WHERE type = 'table'")}
    assert tables == PRIMARY_KEYS.keys(), tables
    actual_fks = set()
    actual_unique = set()
    for table, expected in PRIMARY_KEYS.items():
        columns = db.execute(f"PRAGMA table_info({table})").fetchall()
        key = tuple(r[1] for r in sorted(columns, key=lambda r: r[5]) if r[5])
        assert key == expected, (table, key)
        for r in columns:
            if (table, r[1]) in ENDPOINTS:
                assert bool(r[3]) == ENDPOINTS[table, r[1]], (table, r[1], r[3])
        groups = defaultdict(list)
        for row in db.execute(f"PRAGMA foreign_key_list({table})"):
            groups[row[0]].append(row)
        for rows in groups.values():
            rows.sort(key=lambda r: r[1])
            actual_fks.add((table, tuple(r[3] for r in rows), rows[0][2], tuple(r[4] for r in rows)))
        for index in db.execute(f"PRAGMA index_list({table})"):
            if index[2] and index[3] == "u":
                fields = tuple(r[2] for r in db.execute(f"PRAGMA index_info('{index[1]}')"))
                actual_unique.add((table, fields))
    assert actual_fks == FOREIGN_KEYS, actual_fks ^ FOREIGN_KEYS
    assert actual_unique == UNIQUE_KEYS, actual_unique ^ UNIQUE_KEYS
    assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    assert not db.execute("PRAGMA foreign_key_check").fetchall()


def main():
    with closing(sqlite3.connect(":memory:")) as rebuilt:
        rebuilt.execute("PRAGMA foreign_keys = ON")
        rebuilt.executescript((PROJECT / "database/schema.sql").read_text(encoding="utf-8"))
        rebuilt.executescript((PROJECT / "database/seed.sql").read_text(encoding="utf-8"))
        verify_structure(rebuilt)
        with closing(sqlite3.connect(
            (PROJECT / "database/app.db").as_uri() + "?mode=ro", uri=True
        )) as delivered:
            verify_structure(delivered)
            assert list(rebuilt.iterdump()) == list(delivered.iterdump())
            for label, sql in DATA_CHECKS.items():
                count = delivered.execute(sql).fetchone()[0]
                assert count == 0, (label, count)
                print("PASS:", label)
    print("PASS: 8 tables, 8 primary keys, 11 foreign keys, 8 unique constraints.")
    print("PASS: nullable endpoints, schema/seed rebuild, snapshot identity and integrity.")


if __name__ == "__main__":
    main()
