# CS2 Match Explorer Data Guide

**Snapshot as of 2026-11-11** · HKU COMP3278 · Group 18

## 1. Offline development

The app reads the SQLite file at `database/app.db`. The complete `database/` folder is also compatible with the course starter kit. Original spellings such as `Kraków` are preserved.

| File | Purpose |
|---|---|
| [`database/app.db`](./database/app.db) | Ready-to-use offline snapshot |
| [`database/schema.sql`](./database/schema.sql) | Eight tables, indexes and three query views |
| [`database/seed.sql`](./database/seed.sql) | Match data and provenance |
| [`database/build.sql`](./database/build.sql) | Original starter-kit build script |

To rebuild, run the course command from the directory containing `database/`. In Windows PowerShell, use `./sqlite3.exe` if the CLI executable is in the current directory.

```sh
sqlite3 -bail :memory: ".read database/build.sql"
```

The original course script reproduced the committed SQLite snapshot in a separate directory. Integrity and foreign-key checks passed, and all nine queries ran successfully in the local app.

## 2. Scope and coverage

The snapshot covers 17 selected 2026 events. Each Bounty season groups its main online bracket with its LAN finals. Kraków includes Stage 1 and Cologne includes all three Swiss stages and playoffs. EPL S23 is LAN finals only. Separate qualifiers are out of scope.

The reconciliation covers all listed HLTV Results across 22 source sections for the 17 selected events. Every recorded series has map results that reconcile with its published score. Each map with player data has ten rows.

| Event | Series | Maps | With players | With ADR & assists | No player data | Missing ADR or assists |
|---|---:|---:|---:|---:|---:|---:|
| [BLAST Bounty 2026 Season 1](https://www.hltv.org/events/8876) | 31 | 76 | 76 | 76 | 0 | 0 |
| [IEM Kraków 2026](https://www.hltv.org/events/8240) | 50 | 122 | 122 | 122 | 0 | 0 |
| [PGL Cluj-Napoca 2026](https://www.hltv.org/events/8047) | 41 | 102 | 102 | 102 | 0 | 0 |
| [ESL Pro League Season 23 Finals](https://www.hltv.org/events/8413) | 8 | 23 | 23 | 23 | 0 | 0 |
| [BLAST Open Rotterdam 2026](https://www.hltv.org/events/8248) | 29 | 70 | 70 | 70 | 0 | 0 |
| [IEM Rio 2026](https://www.hltv.org/events/8242) | 30 | 70 | 70 | 70 | 0 | 0 |
| [BLAST Rivals 2026 Season 1](https://www.hltv.org/events/8250) | 13 | 32 | 32 | 32 | 0 | 0 |
| [PGL Astana 2026](https://www.hltv.org/events/8049) | 41 | 96 | 96 | 96 | 0 | 0 |
| [IEM Atlanta 2026](https://www.hltv.org/events/8243) | 30 | 73 | 73 | 73 | 0 | 0 |
| [IEM Cologne Major 2026](https://www.hltv.org/events/8301) | 106 | 202 | 202 | 202 | 0 | 0 |
| [BLAST Bounty 2026 Season 2](https://www.hltv.org/events/9154) | 31 | 81 | 81 | 81 | 0 | 0 |
| [Esports World Cup 2026](https://www.hltv.org/events/8261) | 56 | 115 | 115 | 115 | 0 | 0 |
| [BLAST Open Porto 2026](https://www.hltv.org/events/8249) | 29 | 68 | 68 | 68 | 0 | 0 |
| [ESL Pro League Season 24](https://www.hltv.org/events/8244) | 41 | 99 | 99 | 99 | 0 | 0 |
| [Thunderpick World Championship 2026](https://www.hltv.org/events/8932) | 14 | 37 | 37 | 37 | 0 | 0 |
| [PGL Masters Bucharest 2026](https://www.hltv.org/events/8050) | 41 | 97 | 97 | 97 | 0 | 0 |
| [IEM Beijing 2026](https://www.hltv.org/events/8245) | 30 | 74 | 74 | 74 | 0 | 0 |
| **Total** | **621** | **1,437** | **1,437** | **1,437** | **0** | **0** |

Three HLTV map scoreboards were transcribed from screenshots to complete the snapshot. All 14,370 player-map rows include ADR and assists. The snapshot contains 621 series and 1,437 played maps.

| Competition stage | Complete series | Complete maps | Missing maps |
|---|---:|---:|---:|
| Grand finals | 17/17 | 60/60 | 0 |
| Playoffs including finals and third-place matches | 120/120 | 311/311 | 0 |

### Check map scoreboard coverage

All 1,437 maps have ADR and assists for five players on each team. The offline query below checks for gaps and returns zero rows for this snapshot.

```sqlite
SELECT e.name AS event, m.match_date, m.match_id, m.hltv_match_id,
       t1.name AS team1, t2.name AS team2, mm.map_order, mp.name AS map,
       COUNT(ps.player_id) AS player_rows, COUNT(ps.reported_adr) AS adr_rows,
       COUNT(ps.assists) AS assist_rows
FROM match_maps mm
JOIN matches m USING (match_id)
JOIN stages s USING (stage_id)
JOIN events e USING (event_id)
JOIN maps mp USING (map_id)
JOIN teams t1 ON t1.team_id = m.team1_id
JOIN teams t2 ON t2.team_id = m.team2_id
LEFT JOIN player_map_stats ps USING (match_id, map_id)
GROUP BY m.match_id, mm.map_id
HAVING COUNT(ps.player_id) < 10 OR COUNT(ps.reported_adr) < 10 OR COUNT(ps.assists) < 10
ORDER BY e.start_date, m.match_date, m.match_id, mm.map_order;
```

### Missing grand-final maps

All complete.

### Missing maps from other playoff rounds

The playoff scope combines HLTV’s Playoffs results with additional quarterfinal and third-place matches verified on their match pages. BLAST Rivals S1 group matches 2393335 and 2393336 retain their date-based stage in SQLite and appear under other stages in this list.

All complete.

### Missing maps from other stages

All complete.

## 3. Finding statistics on HLTV

| Page | How to use it |
| --- | --- |
| [Results](https://www.hltv.org/results?event=8244&playoffMatchType=PLAYOFFS) | Select an event and `Grand final` or `Playoffs` under `Match type`. Check the event bracket for additional rounds |
| [Stats → Matches](https://www.hltv.org/stats/matches) | Filter played maps by CS2, date, map and match type. Each row represents one played map |
| [Stats](https://www.hltv.org/stats?csVersion=CS2) | Choose CS2 and add event, team or player context. Combine it with date, map, event type and minimum-map filters |
| [Player match history](https://www.hltv.org/stats/players/matches/11893/zywoo?csVersion=CS2&teamId=9565) | Locate a player’s map by date and map filter. Read ADR and assists from the linked map scoreboard |
| [Map scoreboard](https://www.hltv.org/stats/matches/mapstatsid/243883/the-mongolz-vs-mouz) | Open `STATS` for a played map and use the `Both` scoreboard for `K (hs)`, `D (t)`, `A (f)`, `Op.K-D`, ADR, KAST and Rating. CT and T are side-specific views of the same map |
| [Opening](https://www.hltv.org/stats/players/opening) | Filtered player rates such as opening kills and deaths per round |
| [Grenades](https://www.hltv.org/stats/players/grenades?country=United+States) | Per-round smoke, molotov and HE rates and grenade damage. Filtered aggregates have a different grain from a map's throw count |

Open `STATS` next to a played map and read the five players per team under `Side → Both`. The main number in `A (f)` goes in `assists`, the bracketed value goes in `flash_assists`, and the displayed ADR goes in `reported_adr`. [Kraków grand final · Inferno](https://www.hltv.org/stats/matches/mapstatsid/218565/furia-vs-vitality)

### Provenance and definitions

- The final 30 rows were transcribed from HLTV `Players → Side: Both` screenshots. The MIBR–B8 Nuke enriched existing replay rows, and the G2–PARIVISION Inferno and Team Spirit–M80 Cache added player rows. [MIBR–B8 · Nuke](https://www.hltv.org/stats/matches/mapstatsid/231112/b8-vs-mibr) · [G2–PARIVISION · Inferno](https://www.hltv.org/stats/matches/mapstatsid/240807/g2-vs-parivision) · [Team Spirit–M80 · Cache](https://www.hltv.org/stats/matches/mapstatsid/240965/m80-vs-spirit)
- The ten rows for map 3, Ancient, in the BLAST Bounty S2 quarter-final between FaZe and The MongolZ were transcribed from an HLTV screenshot. [HLTV Ancient](https://www.hltv.org/stats/matches/mapstatsid/234071/the-mongolz-vs-faze)
- The ten rows for map 3, Nuke, in the IEM Atlanta grand final were transcribed from an HLTV screenshot. [HLTV Nuke](https://www.hltv.org/stats/matches/mapstatsid/229180/natus-vincere-vs-gamerlegion)
- The ten rows for map 2, Anubis, in the IEM Atlanta grand final were transcribed from a screenshot of HLTV’s `Players → Side: Both` tables. [HLTV Anubis](https://www.hltv.org/stats/matches/mapstatsid/229170/natus-vincere-vs-gamerlegion)
- HLTV supplies event metadata, supplementary series results and published map scoreboards. `stats_source = 'hltv'` identifies the source of the base scoreboard statistics. Some pages returned HTTP 429 during collection. The affected scoreboards were later completed from HLTV pages or screenshots. [HLTV Terms](https://www.hltv.org/terms)
- CS2dave supplies the public match index and some replay events. Replay scoreboards are accepted after checking round scores and both lineups. `grenades_thrown` counts throw events recognized in the replay export. [CS2dave](https://cs2dave.com/)
- `source_url` records the primary source. `grenades_source_url` records the grenade source. The selected HLTV rows use the published scoreboard values.
- `NULL` is missing. A zero is an observed value. `reported_adr` keeps the published precision. The exact `total_damage` field is currently `NULL`. Q7 calculates estimated damage from `reported_adr × rounds_played` at query time. Replay-only samples generally lack assists, KAST and Rating.

## 4. Tables, keys and field semantics

| Table | Grain and keys | Rows |
|---|---|---:|
| `events` | One event. PK `event_id` | 17 |
| `stages` | One stage. PK `stage_id`, FK `event_id` | 36 |
| `teams` | One canonical team. PK `team_id` | 65 |
| `players` | One observed player identity. PK `player_id` | 343 |
| `matches` | One series. PK `match_id`, FK `stage_id`, `team1_id`, `team2_id` | 621 |
| `maps` | One map. PK `map_id`, unique `code` | 8 |
| `match_maps` | One played map. PK `(match_id, map_id)`, unique `(match_id, map_order)` | 1,437 |
| `player_map_stats` | One player on one played map. PK `(match_id, map_id, player_id)` | 14,370 |

- `best_of` is 1, 3 or 5, inferred from standard completed results or taken from a verified match page. `reported_score_unit` distinguishes maps from BO1 rounds. Use `match_results` for normalized series scores and winner.
- `match_date` follows the HLTV Results date. Unverified times and round numbers remain nullable. See `stage_assignment` for date-based phase attribution. `match_id` is the local key. `hltv_match_id` stores the published ID.
- Current team membership comes from verified published lineups. The `latest_observed_lineups` view gives the last observed lineup and its date. `player_map_stats.team_id` stores the team represented on that map.
- `match_results.map_coverage` reconciles map rows against recorded results. `event_coverage` summarizes the same recorded series by event.

- The same player appears under legacy IDs `27` (`V$M`) and `246` (`vsm`). Include both IDs when aggregating his results.

### Field completeness

| Field | Meaning | Filled during final review | NULL | Total |
|---|---|---:|---:|---:|
| `matches.scheduled_at` | Published start time | 19 | 0 | 621 |
| `matches.round_no` | Round number | 82 | 352 | 621 |
| `matches.bracket_label` | Bracket label | 146 | 30 | 621 |
| `player_map_stats.grenades_thrown` | Grenade throws | 330 | 4,970 | 14,370 |
| `player_map_stats.grenades_source_url` | Grenade source | 330 | 4,970 | 14,370 |
| `player_map_stats.total_damage` | Exact damage | 0 | 14,370 | 14,370 |
| `match_maps.replay_filename` | Replay filename | 0 | 462 | 1,437 |
| `players.current_team_id` | Current team | 0 | 242 | 343 |
| `teams.country_or_region` | Team country or region | 0 | 23 | 65 |

Published match times use the minute shown by HLTV and are stored as ISO 8601 with the Central European UTC offset. The table lists 19 start times filled during the final review. Cross-check sources confirm the fixture or stage dates. ESL’s public archive gives the Swiss-stage window, while the individual minutes come from HLTV.

Earlier backfills also used the HLTV map-stats clock after sampling it against the match page. [HLTV Beijing final](https://www.hltv.org/matches/2400011/the-mongolz-vs-mouz-iem-beijing-2026) · [ESL Beijing schedule](https://pro.eslgaming.com/tour/zh/cs/beijing/eventguide/)

<details>
<summary>19 start times filled during the final review</summary>

| Event | Match | Time (CEST) | Schedule cross-check |
|---|---|---|---|
| BLAST Bounty 2026 Season 2 | [FaZe Clan vs The MongolZ](https://www.hltv.org/matches/2396016/faze-vs-the-mongolz-blast-bounty-2026-season-2-finals) | 2026-07-31 14:30 | [BLAST Bounty archive](https://blast.tv/cs/tournaments/bounty-2026-season-2/match?view=results) |
| Esports World Cup 2026 | [G2 Esports vs M80](https://www.hltv.org/matches/2396561/g2-vs-m80-esports-world-cup-2026) | 2026-08-12 14:10 | [EWC match on BLAST](https://blast.tv/cs/tournaments/Esports%20World%20Cup%202026%20CS2/match/9567101d/g2-m80/matchups) |
| BLAST Open Porto 2026 | [Aurora vs DENDELE](https://www.hltv.org/matches/2396931/aurora-vs-dendele-blast-open-porto-2026) | 2026-08-28 11:00 | [BLAST Porto archive](https://blast.tv/cs/tournaments/open-2026-season-2/match) |
| BLAST Open Porto 2026 | [Vitality vs 9z](https://www.hltv.org/matches/2396935/vitality-vs-9z-blast-open-porto-2026) | 2026-08-29 11:00 | [BLAST Porto archive](https://blast.tv/cs/tournaments/open-2026-season-2/match) |
| BLAST Open Porto 2026 | [Team Spirit vs FURIA](https://www.hltv.org/matches/2396943/spirit-vs-furia-blast-open-porto-2026) | 2026-08-31 11:00 | [BLAST Porto archive](https://blast.tv/cs/tournaments/open-2026-season-2/match) |
| BLAST Open Porto 2026 | [Falcons vs G2 Esports](https://www.hltv.org/matches/2396947/falcons-vs-g2-blast-open-porto-2026) | 2026-09-04 16:00 | [BLAST Porto archive](https://blast.tv/cs/tournaments/open-2026-season-2/match) |
| ESL Pro League Season 24 | [Falcons vs TYLOO](https://www.hltv.org/matches/2398717/falcons-vs-tyloo-esl-pro-league-season-24) | 2026-10-03 11:00 | [ESL stage schedule](https://pro.eslgaming.com/tour/2025/11/esl-pro-league-season-24-additional-information/) |
| ESL Pro League Season 24 | [MOUZ vs M80](https://www.hltv.org/matches/2398722/mouz-vs-m80-esl-pro-league-season-24) | 2026-10-03 17:25 | [ESL stage schedule](https://pro.eslgaming.com/tour/2025/11/esl-pro-league-season-24-additional-information/) |
| ESL Pro League Season 24 | [G2 Esports vs Natus Vincere](https://www.hltv.org/matches/2398723/g2-vs-natus-vincere-esl-pro-league-season-24) | 2026-10-03 18:30 | [ESL stage schedule](https://pro.eslgaming.com/tour/2025/11/esl-pro-league-season-24-additional-information/) |
| ESL Pro League Season 24 | [SHINDEN vs Legacy](https://www.hltv.org/matches/2398726/shinden-vs-legacy-esl-pro-league-season-24) | 2026-10-04 11:00 | [ESL stage schedule](https://pro.eslgaming.com/tour/2025/11/esl-pro-league-season-24-additional-information/) |
| ESL Pro League Season 24 | [9z vs TYLOO](https://www.hltv.org/matches/2398727/9z-vs-tyloo-esl-pro-league-season-24) | 2026-10-04 13:30 | [ESL stage schedule](https://pro.eslgaming.com/tour/2025/11/esl-pro-league-season-24-additional-information/) |
| ESL Pro League Season 24 | [Falcons vs Aurora](https://www.hltv.org/matches/2398728/falcons-vs-aurora-esl-pro-league-season-24) | 2026-10-04 14:20 | [ESL stage schedule](https://pro.eslgaming.com/tour/2025/11/esl-pro-league-season-24-additional-information/) |
| ESL Pro League Season 24 | [FURIA vs MOUZ](https://www.hltv.org/matches/2398729/furia-vs-mouz-esl-pro-league-season-24) | 2026-10-04 16:25 | [ESL stage schedule](https://pro.eslgaming.com/tour/2025/11/esl-pro-league-season-24-additional-information/) |
| ESL Pro League Season 24 | [BetBoom Team vs M80](https://www.hltv.org/matches/2398732/betboom-vs-m80-esl-pro-league-season-24) | 2026-10-04 19:10 | [ESL stage schedule](https://pro.eslgaming.com/tour/2025/11/esl-pro-league-season-24-additional-information/) |
| ESL Pro League Season 24 | [Legacy vs 1win](https://www.hltv.org/matches/2398736/legacy-vs-1win-esl-pro-league-season-24) | 2026-10-05 13:30 | [ESL stage schedule](https://pro.eslgaming.com/tour/2025/11/esl-pro-league-season-24-additional-information/) |
| ESL Pro League Season 24 | [9z vs Natus Vincere](https://www.hltv.org/matches/2398735/9z-vs-natus-vincere-esl-pro-league-season-24) | 2026-10-05 14:20 | [ESL stage schedule](https://pro.eslgaming.com/tour/2025/11/esl-pro-league-season-24-additional-information/) |
| ESL Pro League Season 24 | [Team Spirit vs MOUZ](https://www.hltv.org/matches/2398737/spirit-vs-mouz-esl-pro-league-season-24) | 2026-10-05 16:25 | [ESL stage schedule](https://pro.eslgaming.com/tour/2025/11/esl-pro-league-season-24-additional-information/) |
| ESL Pro League Season 24 | [9z vs BetBoom Team](https://www.hltv.org/matches/2398744/9z-vs-betboom-esl-pro-league-season-24) | 2026-10-06 16:30 | [ESL stage schedule](https://pro.eslgaming.com/tour/2025/11/esl-pro-league-season-24-additional-information/) |
| Thunderpick World Championship 2026 | [Legacy vs PARIVISION](https://www.hltv.org/matches/2399386/legacy-vs-parivision-thunderpick-world-championship-2026) | 2026-10-14 17:40 | [BLAST broadcast archive](https://blast.tv/cs/tournaments/thunderpick-world-championship-2026/match?view=results) |

</details>

Round numbers come from explicit HLTV labels where available. Unambiguous Swiss rounds are also checked using equal pre-match records, all 33 stage fixtures and agreement with published round numbers. Bracket labels use published text or the verified Swiss round. [ESL S24](https://pro.eslgaming.com/tour/2025/11/esl-pro-league-season-24-additional-information/) · [PGL Astana](https://www.pglesports.com/cs2/pgl-astana-2026/) · [PGL Cluj-Napoca](https://www.pglesports.com/cs2/pgl-cluj-napoca-2026/) · [ESL Cologne Stage 3](https://pro.eslgaming.com/tour/2026/02/iem-cologne-2026-stage-3-update/)

Grenade throws cover 940 of 1,437 maps. This pass rechecked 68 missing maps with replay filenames and added 33, including 22 with verified replay fragments. Another 462 lack verified filenames, and 35 still have unresolved replay or player checks. The parsed JSON lacks per-hit damage events and no verifiable raw demo was obtained, so exact damage remains `NULL`. [CS2dave](https://cs2dave.com/)

Of the 35 still unverified, 15 lacked a verifiable full set of rounds, 10 had kills and deaths that did not reconcile with HLTV, and 10 had unresolved player identities.

For combined maps, `grenades_source_url` points to the first part. Both sources are listed below.

<details>
<summary>Replay fragments</summary>

| Match ID | Map | Sources |
|---:|---|---|
| 2393083 | `de_ancient` | [Part 1](https://cs2dave.com/api/demos/2393083_spirit-vs-liquid-m1-ancient-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2393083_spirit-vs-liquid-m1-ancient-p2.dem) |
| 2393086 | `de_dust2` | [Part 1](https://cs2dave.com/api/demos/2393086_b8-vs-natus-vincere-m3-dust2-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2393086_b8-vs-natus-vincere-m3-dust2-p2.dem) |
| 2393224 | `de_dust2` | [Part 1](https://cs2dave.com/api/demos/2393224_vitality-vs-g2-m3-dust2-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2393224_vitality-vs-g2-m3-dust2-p2.dem) |
| 2393224 | `de_mirage` | [Part 1](https://cs2dave.com/api/demos/2393224_vitality-vs-g2-m1-mirage-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2393224_vitality-vs-g2-m1-mirage-p2.dem) |
| 2393227 | `de_nuke` | [Part 1](https://cs2dave.com/api/demos/2393227_liquid-vs-3dmax-m1-nuke-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2393227_liquid-vs-3dmax-m1-nuke-p2.dem) |
| 2393231 | `de_ancient` | [Part 1](https://cs2dave.com/api/demos/2393231_legacy-vs-hotu-m2-ancient-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2393231_legacy-vs-hotu-m2-ancient-p2.dem) |
| 2393243 | `de_overpass` | [Part 1](https://cs2dave.com/api/demos/2393243_furia-vs-vitality-m1-overpass-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2393243_furia-vs-vitality-m1-overpass-p2.dem) |
| 2394161 | `de_ancient` | [Part 1](https://cs2dave.com/api/demos/2394161_natus-vincere-vs-gamerlegion-m2-ancient-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2394161_natus-vincere-vs-gamerlegion-m2-ancient-p2.dem) |
| 2394166 | `de_nuke` | [Part 1](https://cs2dave.com/api/demos/2394166_faze-vs-vitality-m1-nuke-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2394166_faze-vs-vitality-m1-nuke-p2.dem) |
| 2394168 | `de_mirage` | [Part 1](https://cs2dave.com/api/demos/2394168_gamerlegion-vs-liquid-m1-mirage-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2394168_gamerlegion-vs-liquid-m1-mirage-p2.dem) |
| 2394169 | `de_dust2` | [Part 1](https://cs2dave.com/api/demos/2394169_betboom-vs-pain-m1-dust2-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2394169_betboom-vs-pain-m1-dust2-p2.dem) |
| 2394864 | `de_dust2` | [Part 1](https://cs2dave.com/api/demos/2394864_nrg-vs-big-m1-dust2-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2394864_nrg-vs-big-m1-dust2-p2.dem) |
| 2394869 | `de_nuke` | [Part 1](https://cs2dave.com/api/demos/2394869_legacy-vs-mibr-nuke-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2394869_legacy-vs-mibr-nuke-p2.dem) |
| 2394893 | `de_mirage` | [Part 1](https://cs2dave.com/api/demos/2394893_g2-vs-big-m2-mirage-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2394893_g2-vs-big-m2-mirage-p2.dem) |
| 2394905 | `de_nuke` | [Part 1](https://cs2dave.com/api/demos/2394905_mouz-vs-legacy-m2-nuke-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2394905_mouz-vs-legacy-m2-nuke-p2.dem) |
| 2394973 | `de_ancient` | [Part 1](https://cs2dave.com/api/demos/2394973_fut-vs-g2-m2-ancient-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2394973_fut-vs-g2-m2-ancient-p2.dem) |
| 2394984 | `de_inferno` | [Part 1](https://cs2dave.com/api/demos/2394984_parivision-vs-legacy-m1-inferno-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2394984_parivision-vs-legacy-m1-inferno-p2.dem) |
| 2394991 | `de_anubis` | [Part 1](https://cs2dave.com/api/demos/2394991_natus-vincere-vs-falcons-m3-anubis-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2394991_natus-vincere-vs-falcons-m3-anubis-p2.dem) |
| 2394999 | `de_anubis` | [Part 1](https://cs2dave.com/api/demos/2394999_falcons-vs-vitality-m1-anubis-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2394999_falcons-vs-vitality-m1-anubis-p2.dem) |
| 2396001 | `de_anubis` | [Part 1](https://cs2dave.com/api/demos/2396001_dendele-vs-furia-m1-anubis-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2396001_dendele-vs-furia-m1-anubis-p2.dem) |
| 2396578 | `de_inferno` | [Part 1](https://cs2dave.com/api/demos/2396578_aurora-vs-m80-m2-inferno-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2396578_aurora-vs-m80-m2-inferno-p2.dem) |
| 2399744 | `de_nuke` | [Part 1](https://cs2dave.com/api/demos/2399744_nemiga-vs-dendele-m1-nuke-p1.dem) · [Part 2](https://cs2dave.com/api/demos/2399744_nemiga-vs-dendele-m1-nuke-p2.dem) |

</details>

Team regions and current teams use verified HLTV flags and current lineups. [HLTV G2 roster](https://www.hltv.org/stats/teams/5995/g2)

## 5. Nine offline queries and detail pages

Run `python app/server.py` from the repository root to start the local app. See the [README](README.md) for launch steps. The app reads the nine feature queries below from [app/queries.sql](app/queries.sql) and binds named parameters through Python `sqlite3`. For example, `event_id=8245` is Beijing and `match_id=2400011` is its grand final.

Click an event name in Q1 to see its matches (Q3) and player leaderboard (Q7). Click **View match**, then choose any played map to see the map results (Q4) and both teams' player scoreboard (Q9). Match details initially show the first map. You can also choose a series from Q9 in the navigation.

```sql
-- Q1: Event search
SELECT event_id, name, start_date, end_date, prize_pool, event_mode
FROM events
WHERE start_date <= :to_date AND end_date >= :from_date AND prize_pool >= :min_prize
ORDER BY start_date, event_id;

-- Q2: Latest observed lineup
SELECT nickname, match_date, match_id
FROM latest_observed_lineups
WHERE team_id = :team_id
ORDER BY nickname;

-- Q3: Series by event and date
SELECT r.match_date, m.scheduled_at,
       CASE WHEN m.round_no IS NOT NULL THEN s.name || ' · Round ' || m.round_no
            WHEN m.bracket_label IS NOT NULL THEN s.name || ' · ' || m.bracket_label
            ELSE s.name END AS stage,
       a.name AS team1, b.name AS team2,
       r.best_of, r.status, r.team1_map_wins, r.team2_map_wins, r.map_coverage, r.match_id
FROM match_results r
JOIN matches m ON m.match_id = r.match_id
JOIN stages s ON s.stage_id = r.stage_id
JOIN teams a ON a.team_id = r.team1_id
JOIN teams b ON b.team_id = r.team2_id
WHERE r.event_id = :event_id AND r.match_date BETWEEN :from_date AND :to_date
ORDER BY COALESCE(datetime(m.scheduled_at), datetime(r.match_date)), r.match_id;

-- Q4: Played maps and winners
SELECT mm.map_order, mp.name AS map, a.name AS team1, b.name AS team2,
       mm.team1_rounds, mm.team2_rounds,
       CASE WHEN mm.team1_rounds > mm.team2_rounds THEN a.name ELSE b.name END AS winner,
       mm.map_id
FROM match_maps mm
JOIN maps mp USING (map_id)
JOIN matches m USING (match_id)
JOIN teams a ON a.team_id = m.team1_id
JOIN teams b ON b.team_id = m.team2_id
WHERE mm.match_id = :match_id
ORDER BY mm.map_order;

-- Q5: Head-to-head series totals
SELECT a.name AS team_a, b.name AS team_b, COUNT(r.match_id) AS series_played,
       COALESCE(SUM(r.winner_team_id = a.team_id), 0) AS team_a_wins,
       COALESCE(SUM(r.winner_team_id = b.team_id), 0) AS team_b_wins,
       ROUND(100.0 * SUM(r.winner_team_id = a.team_id) / NULLIF(COUNT(r.match_id), 0), 1) AS team_a_win_pct,
       ROUND(100.0 * SUM(r.winner_team_id = b.team_id) / NULLIF(COUNT(r.match_id), 0), 1) AS team_b_win_pct
FROM teams a JOIN teams b ON b.team_id = :team_b AND a.team_id <> b.team_id
LEFT JOIN match_results r ON r.status = 'completed' AND r.match_date BETWEEN :from_date AND :to_date
 AND ((r.team1_id = a.team_id AND r.team2_id = b.team_id)
   OR (r.team1_id = b.team_id AND r.team2_id = a.team_id))
WHERE a.team_id = :team_a
GROUP BY a.team_id, a.name, b.team_id, b.name;

-- Q6: Team map performance
WITH observed AS (
    SELECT mp.map_id, mp.name,
           CASE WHEN m.team1_id = :team_id THEN mm.team1_rounds > mm.team2_rounds
                ELSE mm.team2_rounds > mm.team1_rounds END AS won
    FROM match_maps mm JOIN matches m USING (match_id) JOIN maps mp USING (map_id)
    WHERE m.status = 'completed' AND m.match_date BETWEEN :from_date AND :to_date
      AND :team_id IN (m.team1_id, m.team2_id)
)
SELECT name, COUNT(*) AS maps_played, SUM(won) AS map_wins,
       ROUND(100.0 * SUM(won) / COUNT(*), 1) AS map_win_pct
FROM observed GROUP BY map_id, name HAVING COUNT(*) >= :min_maps
ORDER BY map_win_pct DESC, maps_played DESC, name;

-- Q7: Sampled player leaderboard
SELECT p.nickname, COUNT(*) AS maps_with_stats, SUM(ps.kills) AS kills,
       SUM(ps.deaths) AS deaths, ROUND(1.0 * SUM(ps.kills) / NULLIF(SUM(ps.deaths), 0), 2) AS kd,
       SUM(ps.headshot_kills) AS headshot_kills, SUM(ps.opening_kills) AS opening_kills,
       COUNT(ps.reported_adr) AS maps_with_reported_adr,
       CAST(ROUND(ROUND(SUM(ps.reported_adr * ps.rounds_played), 1)) AS INTEGER) AS estimated_total_damage,
       -- Round the weighted ADR in tenths to avoid floating-point errors at half steps.
       ROUND(ROUND(SUM(ps.reported_adr * ps.rounds_played) * 10) /
           NULLIF(SUM(CASE WHEN ps.reported_adr IS NOT NULL THEN ps.rounds_played END), 0)) / 10.0 AS sampled_adr,
       COUNT(ps.assists) AS maps_with_assists, SUM(ps.assists) AS sampled_assists
FROM player_map_stats ps
JOIN players p USING (player_id)
JOIN matches m USING (match_id)
JOIN stages s USING (stage_id)
WHERE s.event_id = :event_id
GROUP BY p.player_id, p.nickname HAVING COUNT(*) >= :min_maps
ORDER BY kd DESC, maps_with_stats DESC, p.player_id;

-- Q8: Teams without an observed map
SELECT t.team_id, t.name
FROM teams t
WHERE NOT EXISTS (
    SELECT 1 FROM match_maps mm JOIN matches m USING (match_id)
    WHERE mm.map_id = :map_id AND m.status = 'completed'
      AND m.match_date BETWEEN :from_date AND :to_date
      AND t.team_id IN (m.team1_id, m.team2_id)
)
ORDER BY t.name;

-- Q9: Player scoreboard for one map in a series
SELECT t.name AS team, p.nickname, ps.kills, ps.deaths, ps.assists,
       ps.headshot_kills, ps.opening_kills, ps.reported_adr AS adr, ps.kast_pct, ps.rating_3
FROM player_map_stats ps
JOIN players p USING (player_id)
JOIN teams t USING (team_id)
JOIN matches m USING (match_id)
WHERE ps.match_id = :match_id AND ps.map_id = :map_id
ORDER BY ps.team_id <> m.team1_id, ps.kills DESC, p.nickname, p.player_id;
```

Q3 shows `scheduled_at` with the Central European UTC offset. It sorts by start time and filters by `match_date`. The `stage` column shows the stage and numbered round when available, otherwise the stage and bracket label, or just the stage when both are missing.

Q7 labels `estimated_total_damage` as “Estimated Total Damage.” It sums `ADR × rounds played` over maps with published ADR and rounds the estimate to a whole number. For weighted ADR, it divides the estimated sum at tenths precision by the corresponding total rounds and reports one decimal place. `maps_with_reported_adr` shows how many maps contributed.

Q5 preserves valid pairs without a recorded meeting. Q6 counts recorded maps. Q8 includes teams with no matches in the selected period.

Q9 uses `match_id` and `map_id` to fetch one played map. It shows the team represented in that match, nickname, kills, deaths, assists, headshot kills, opening kills, ADR, KAST, and Rating 3.0. The page groups players by team and sorts by kills within each team. For example, open IEM Beijing 2026, select The MongolZ vs MOUZ, and switch from Mirage to Dust2 or Inferno.
