# ER Diagrams and Schema Verification

The two diagrams describe the same model and correspond to [database/schema.sql](../database/schema.sql). The model has **six entity sets and eight tables**. Last verified on **2026-11-24**.

- [Two-page vector PDF](../output/pdf/ER_Diagrams.pdf) for zooming and report use.
- [Core diagram SVG](er_core.svg) and [performance diagram SVG](er_performance.svg) are editable. The PNG versions appear below.
- Run `python docs/verify_er_schema.py` from the repository root to verify keys, foreign keys, the SQL mapping for participation constraints, and the current snapshot.

## 1. Notation and diagrams

Rectangles represent entity sets, diamonds represent relationship sets, and ellipses represent attributes. Primary keys are underlined. Arrows point to the one side of a relationship. Double lines indicate total participation and single lines indicate partial participation. Endpoint labels such as `0..N`, `0..1`, and `1..1` give the range of relationship occurrences for one entity.

The diagrams follow the Constraints, Keys, and ER summary slides in the course's `02_ER_model.pdf`. They show primary keys and selected attributes. Foreign keys are represented by relationships, and the full column reference appears at the end of this page.

![Figure 1. Six entity sets and their binary relationships](er_core.png)

![Figure 2. The player performance relationship for one played map](er_performance.png)

Match, Map, Player, and Team in Figure 2 are the same entity sets as in Figure 1. The four-way `Performance` relationship stores a player's statistics while representing a team on a specific map in a match. `Played` is the many-to-many relationship between Match and Map. It records map order, round scores, and replay provenance.

## 2. Entity sets and primary keys

| Entity set | Table | Primary key | Other identity constraints |
|---|---|---|---|
| Event | `events` | `event_id` | `name` is unique and required |
| Stage | `stages` | `stage_id` | `name` and `display_order` are each unique within an event |
| Team | `teams` | `team_id` | `name` is unique and required |
| Player | `players` | `player_id` | Multiple players can share a nickname |
| Match | `matches` | `match_id` | `hltv_match_id` is nullable and unique. The app stores the local key and HLTV ID separately |
| Map | `maps` | `map_id` | `name` and `code` are each unique and required |

## 3. Cardinality, participation, and foreign keys

| Relationship | Participation per entity on the left | Participation per entity on the right | SQLite implementation |
|---|---|---|---|
| Event — HasStage — Stage | Event `0..N`, partial | Stage `1..1`, total | `stages.event_id NOT NULL REFERENCES events` |
| Stage — Schedules — Match | Stage `0..N`, partial | Match `1..1`, total | `matches.stage_id NOT NULL REFERENCES stages` |
| Team — Team1 — Match | Team `0..N`, partial | Match `1..1`, total | `matches.team1_id NOT NULL REFERENCES teams` |
| Team — Team2 — Match | Team `0..N`, partial | Match `1..1`, total | `matches.team2_id NOT NULL REFERENCES teams` |
| Player — CurrentTeam — Team | Player `0..1`, partial | Team `0..N`, partial | Nullable foreign key `players.current_team_id` |
| Player — LastObserved — Team | Player `1..1`, total | Team `0..N`, partial | Required foreign key `players.last_observed_team_id`. Player stores the observation date |
| Match — Played — Map | Match `0..N`, partial | Map `0..N`, partial | Two required foreign keys and a composite primary key in `match_maps` |
| Performance (Player, Team, Match, Map) | Each entity can participate `0..N` times | Partial participation for all four entity sets | Each row has required references in `player_map_stats` |

An event can have no stages yet, a stage can have no matches yet, and a scheduled match can have no map results. Every stored `Played` or `Performance` row must reference existing records. The diagrams show the participation allowed by the schema, including for entities with no related records yet.

## 4. Relationship tables and composite keys

### Played → match_maps

- The primary key `(match_id, map_id)` allows at most one row per map in a series.
- `UNIQUE(match_id, map_order)` gives each played map a distinct position within its series.
- `match_id` references `matches.match_id` and `map_id` references `maps.map_id`.
- Relationship attributes include `map_order`, `team1_rounds`, `team2_rounds`, `replay_filename`, and `source_url`.

### Performance → player_map_stats

- The primary key `(match_id, map_id, player_id)` identifies one player's statistics for one complete played map.
- The functional dependency `(match_id, map_id, player_id) → team_id` assigns each player to one team on that played map. Figure 2 records this additional constraint on the four-way relationship.
- `FOREIGN KEY(match_id, map_id) REFERENCES match_maps(match_id, map_id)` requires the match and map combination to exist in `Played`.
- `player_id` references `players.player_id` and `team_id` references `teams.team_id`. The row's `team_id` records the team the player represented on that map.
- Three columns form the primary key. The relationship connects four entity sets because the primary key determines the fourth, Team.

## 5. Schema constraints and snapshot checks

| Rule | Enforcement or verification |
|---|---|
| Primary keys for eight tables, 11 foreign keys, and eight additional unique constraints | Verified using SQLite PRAGMA commands. Each composite foreign key counts as one constraint |
| Optional or required endpoints in binary relationships | Checked against `NOT NULL` declarations. Current team is optional and last observed team is required |
| The two teams in a match are distinct | `CHECK(team1_id <> team2_id)` |
| Map order is positive and unique within the match, and round scores are nonnegative and unequal | `CHECK` and `UNIQUE` constraints |
| Statistics are nonnegative and headshot kills cannot exceed total kills | `CHECK` constraints in `schema.sql` |
| Each played map has five players per side, each representing one of the two teams in the match | Cross-table checks passed for all 1,437 played maps |
| Player rounds equal the sum of both teams' rounds, and recorded map results agree with the series scores | Snapshot checks passed |
| Parent rows such as a stage or map may exist before related rows are added | SQLite allows these states, as shown by partial participation in the ER diagram |

Cross-table rules such as ten players per played map are verified by the snapshot checks. The schema expresses the allowed participation of each entity set, and the script checks those batch-level rules on the supplied data.

Rebuilding from `schema.sql` and `seed.sql` in an in-memory SQLite database reproduces the supplied `app.db` tables, views, indexes, and data. The verifier also checks both composite primary keys and the composite foreign key.

## 6. Column reference

The fields below come from the SQLite metadata for `schema.sql`. A number after PK shows a column's position in the primary key, and NN denotes an explicit `NOT NULL` declaration. A single-column `INTEGER PRIMARY KEY` follows SQLite's primary-key semantics.

### events

| Column | Type | Constraints |
|---|---|---|
| `event_id` | `INTEGER` | PK1 |
| `name` | `TEXT` | NN |
| `start_date` | `TEXT` | NN |
| `end_date` | `TEXT` | NN |
| `prize_pool` | `INTEGER` | Nullable |
| `event_mode` | `TEXT` | NN |
| `location` | `TEXT` | NN |
| `source_url` | `TEXT` | NN |

### maps

| Column | Type | Constraints |
|---|---|---|
| `map_id` | `INTEGER` | PK1 |
| `name` | `TEXT` | NN |
| `code` | `TEXT` | NN |

### match_maps

| Column | Type | Constraints |
|---|---|---|
| `match_id` | `INTEGER` | PK1, NN |
| `map_id` | `INTEGER` | PK2, NN |
| `map_order` | `INTEGER` | NN |
| `team1_rounds` | `INTEGER` | NN |
| `team2_rounds` | `INTEGER` | NN |
| `replay_filename` | `TEXT` | Nullable |
| `source_url` | `TEXT` | NN |

### matches

| Column | Type | Constraints |
|---|---|---|
| `match_id` | `INTEGER` | PK1 |
| `hltv_match_id` | `INTEGER` | Nullable |
| `stage_id` | `INTEGER` | NN |
| `team1_id` | `INTEGER` | NN |
| `team2_id` | `INTEGER` | NN |
| `match_date` | `TEXT` | NN |
| `scheduled_at` | `TEXT` | Nullable |
| `best_of` | `INTEGER` | Nullable |
| `status` | `TEXT` | NN |
| `round_no` | `INTEGER` | Nullable |
| `bracket_label` | `TEXT` | Nullable |
| `reported_team1_score` | `INTEGER` | Nullable |
| `reported_team2_score` | `INTEGER` | Nullable |
| `reported_score_unit` | `TEXT` | Nullable |
| `stage_assignment` | `TEXT` | NN |
| `source_name` | `TEXT` | NN |
| `source_url` | `TEXT` | NN |

### player_map_stats

| Column | Type | Constraints |
|---|---|---|
| `match_id` | `INTEGER` | PK1, NN |
| `map_id` | `INTEGER` | PK2, NN |
| `player_id` | `INTEGER` | PK3, NN |
| `team_id` | `INTEGER` | NN |
| `kills` | `INTEGER` | NN |
| `deaths` | `INTEGER` | NN |
| `assists` | `INTEGER` | Nullable |
| `total_damage` | `INTEGER` | Nullable |
| `rounds_played` | `INTEGER` | NN |
| `headshot_kills` | `INTEGER` | NN |
| `opening_kills` | `INTEGER` | NN |
| `opening_deaths` | `INTEGER` | NN |
| `grenades_thrown` | `INTEGER` | Nullable |
| `reported_adr` | `REAL` | Nullable |
| `kast_pct` | `REAL` | Nullable |
| `rating_3` | `REAL` | Nullable |
| `flash_assists` | `INTEGER` | Nullable |
| `stats_source` | `TEXT` | NN |
| `source_url` | `TEXT` | NN |
| `grenades_source_url` | `TEXT` | Nullable |

### players

| Column | Type | Constraints |
|---|---|---|
| `player_id` | `INTEGER` | PK1 |
| `nickname` | `TEXT` | NN |
| `country_or_region` | `TEXT` | Nullable |
| `current_team_id` | `INTEGER` | Nullable |
| `last_observed_team_id` | `INTEGER` | NN |
| `last_observed_date` | `TEXT` | NN |

### stages

| Column | Type | Constraints |
|---|---|---|
| `stage_id` | `INTEGER` | PK1 |
| `event_id` | `INTEGER` | NN |
| `name` | `TEXT` | NN |
| `format` | `TEXT` | NN |
| `display_order` | `INTEGER` | NN |
| `source_section` | `TEXT` | NN |
| `source_url` | `TEXT` | NN |

### teams

| Column | Type | Constraints |
|---|---|---|
| `team_id` | `INTEGER` | PK1 |
| `name` | `TEXT` | NN |
| `country_or_region` | `TEXT` | Nullable |
