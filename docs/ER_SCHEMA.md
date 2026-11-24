# 正式 ER 图与 schema 核对

更新于 **2026-11-24**，对应当前 `database/schema.sql`。图分两幅表达同一个模型，共 **6 个实体集、8 张表**。

- [两页矢量 PDF](../output/pdf/ER_Diagrams.pdf) 用于放大审阅和导入报告。
- [图 1 SVG](er_core.svg) 与 [图 2 SVG](er_performance.svg) 可以继续编辑；下方 PNG 可直接插入 Word。
- 在仓库根目录运行 `python docs/verify_er_schema.py`，复核键、外键、参与约束的 SQL 映射及当前数据。

## 1. 图例与两幅图

矩形为实体集，菱形为联系集，椭圆为属性。实体主键带下划线。箭头指向“一”的一侧；双线为全参与，单线为部分参与。端点旁的 `0..N / 0..1 / 1..1` 表示一个实体在该联系中参与的次数。

记号按课程 `02_ER_model.pdf` 中的 Constraints、Keys 和 ER 总结页绘制。图中展示主键与主要业务属性，其余字段列在文末，外键通过联系表达。

![图 1：六个实体与二元联系](er_core.png)

![图 2：同一模型的逐图选手表现联系](er_performance.png)

图 2 再次画出的 Match、Map、Player、Team 是图 1 的同名实体集。`Performance` 为四元联系，含义是“某选手代表某队，在某场比赛的某张地图上取得这些统计”。`Played` 为 Match 与 Map 的多对多联系，含地图顺序、回合比分和录像来源等属性。

## 2. 六个实体集与主键

| 实体集 | 关系表 | 主键 | 其他身份约束 |
|---|---|---|---|
| Event | `events` | `event_id` | `name` 唯一且非空 |
| Stage | `stages` | `stage_id` | 同届赛事内 `name` 和 `display_order` 分别唯一 |
| Team | `teams` | `team_id` | `name` 唯一且非空 |
| Player | `players` | `player_id` | 昵称可重名 |
| Match | `matches` | `match_id` | `hltv_match_id` 可空且唯一；本地主键与站点 ID 分开保存 |
| Map | `maps` | `map_id` | `name`、`code` 各自唯一且非空 |

## 3. 基数、参与约束与外键

| 联系 | 每个左侧实体的参与次数 | 每个右侧实体的参与次数 | schema 的实现 |
|---|---|---|---|
| Event — HasStage — Stage | Event `0..N`，部分参与 | Stage `1..1`，全参与 | `stages.event_id NOT NULL REFERENCES events` |
| Stage — Schedules — Match | Stage `0..N`，部分参与 | Match `1..1`，全参与 | `matches.stage_id NOT NULL REFERENCES stages` |
| Team — Team1 — Match | Team `0..N`，部分参与 | Match `1..1`，全参与 | `matches.team1_id NOT NULL REFERENCES teams` |
| Team — Team2 — Match | Team `0..N`，部分参与 | Match `1..1`，全参与 | `matches.team2_id NOT NULL REFERENCES teams` |
| Player — CurrentTeam — Team | Player `0..1`，部分参与 | Team `0..N`，部分参与 | `players.current_team_id` 可空外键 |
| Player — LastObserved — Team | Player `1..1`，全参与 | Team `0..N`，部分参与 | `players.last_observed_team_id` 非空外键；观测日期存于 Player |
| Match — Played — Map | Match `0..N`，部分参与 | Map `0..N`，部分参与 | `match_maps` 的两个非空外键及复合主键 |
| Performance 的四个实体端点 | 每个实体均可参与 `0..N` 次 | 四个实体集均为部分参与 | 通过 `player_map_stats` 的非空端点列保存每条联系 |

Event 可以尚未配置阶段，Stage 可以尚未排赛，未开赛的 Match 可以没有地图结果。已有一条 Played 或 Performance 记录时，其引用的对象必须存在。当前样本已有完整计分板，ER 的参与约束仍按 schema 允许的状态绘制。

## 4. 两张联系表与复合键

### Played → match_maps

- 主键 `(match_id, map_id)` 保证同一场系列赛对同一地图最多一条记录。
- `UNIQUE(match_id, map_order)` 保证同场的地图顺序号唯一。
- `match_id → matches.match_id`，`map_id → maps.map_id`。
- 联系属性包括 `map_order`、`team1_rounds`、`team2_rounds`、`replay_filename` 和 `source_url`。
- 因此现有 schema 的适用边界包含“同场系列赛不重复同一地图”。

### Performance → player_map_stats

- 主键 `(match_id, map_id, player_id)` 标识一名选手在一个已打地图上的表现。每条记录代表一次完整地图的选手统计。
- 函数依赖 `(match_id, map_id, player_id) → team_id` 规定该选手在这一张图中只代表一队。这是四元联系的额外约束，在图 2 的注释中注明。
- `FOREIGN KEY(match_id, map_id) REFERENCES match_maps(match_id, map_id)` 确保所选 Match–Map 组合确实已登记在 Played 中。
- `player_id → players.player_id`，`team_id → teams.team_id`。历史代表队取该记录的 `team_id`。
- 主键中有三个列，但联系连接四个实体；`team_id` 由主键决定。这使当前 schema 与图中的 Performance 定义一致。

## 5. schema 已强制与数据验收的边界

| 规则 | 验证方式与当前结果 |
|---|---|
| 8 张表的主键、11 条外键、8 个额外 UNIQUE 约束 | 核对 SQLite PRAGMA；复合外键按一条计 |
| 二元联系的非空／可空端点 | 核对 `NOT NULL`；当前战队允许 NULL，最近观测战队必须存在 |
| Match 双方战队不同 | `CHECK(team1_id <> team2_id)` |
| Played 的地图顺序为正、比分非负且非平局 | `CHECK` 与 `UNIQUE` |
| 统计非负、爆头数不超过击杀数等 | `schema.sql` 中的列级 `CHECK` |
| 每张图双方各 5 人、历史代表队属于比赛双方 | 跨表数据验收；当前 1,437 张地图全部通过 |
| 选手参赛回合数等于双方回合数之和，系列赛与逐图比分一致 | 数据验收；当前快照全部通过 |
| 仅有阶段或地图目录的父记录允许尚未有子记录 | ER 的部分参与与 schema 的允许状态一致 |

当前 schema 对“每图 10 人”等跨表业务规则没有触发器。图中 Performance 各实体集的部分参与，以及下方检查脚本，分别表达结构允许的状态和当前快照的数据检查。正式报告应说明这一区别。

按 `schema.sql + seed.sql` 在内存重建后，与 `app.db` 的表、视图、索引定义及数据逐项一致。结构核对脚本也检查两个复合主键、复合外键和上述数据验收规则。

## 6. 全字段对照

以下字段清单来自当前 `schema.sql` 的 SQLite 元数据。PK 后的数字表示复合主键中的顺序，NN 表示 SQL 显式声明非空。单列 `INTEGER PRIMARY KEY` 由 SQLite 主键语义保证标识。

### events

| 字段 | 类型 | 标记 |
|---|---|---|
| `event_id` | `INTEGER` | PK1 |
| `name` | `TEXT` | NN |
| `start_date` | `TEXT` | NN |
| `end_date` | `TEXT` | NN |
| `prize_pool` | `INTEGER` | 可空 |
| `event_mode` | `TEXT` | NN |
| `location` | `TEXT` | NN |
| `source_url` | `TEXT` | NN |

### maps

| 字段 | 类型 | 标记 |
|---|---|---|
| `map_id` | `INTEGER` | PK1 |
| `name` | `TEXT` | NN |
| `code` | `TEXT` | NN |

### match_maps

| 字段 | 类型 | 标记 |
|---|---|---|
| `match_id` | `INTEGER` | PK1, NN |
| `map_id` | `INTEGER` | PK2, NN |
| `map_order` | `INTEGER` | NN |
| `team1_rounds` | `INTEGER` | NN |
| `team2_rounds` | `INTEGER` | NN |
| `replay_filename` | `TEXT` | 可空 |
| `source_url` | `TEXT` | NN |

### matches

| 字段 | 类型 | 标记 |
|---|---|---|
| `match_id` | `INTEGER` | PK1 |
| `hltv_match_id` | `INTEGER` | 可空 |
| `stage_id` | `INTEGER` | NN |
| `team1_id` | `INTEGER` | NN |
| `team2_id` | `INTEGER` | NN |
| `match_date` | `TEXT` | NN |
| `scheduled_at` | `TEXT` | 可空 |
| `best_of` | `INTEGER` | 可空 |
| `status` | `TEXT` | NN |
| `round_no` | `INTEGER` | 可空 |
| `bracket_label` | `TEXT` | 可空 |
| `reported_team1_score` | `INTEGER` | 可空 |
| `reported_team2_score` | `INTEGER` | 可空 |
| `reported_score_unit` | `TEXT` | 可空 |
| `stage_assignment` | `TEXT` | NN |
| `source_name` | `TEXT` | NN |
| `source_url` | `TEXT` | NN |

### player_map_stats

| 字段 | 类型 | 标记 |
|---|---|---|
| `match_id` | `INTEGER` | PK1, NN |
| `map_id` | `INTEGER` | PK2, NN |
| `player_id` | `INTEGER` | PK3, NN |
| `team_id` | `INTEGER` | NN |
| `kills` | `INTEGER` | NN |
| `deaths` | `INTEGER` | NN |
| `assists` | `INTEGER` | 可空 |
| `total_damage` | `INTEGER` | 可空 |
| `rounds_played` | `INTEGER` | NN |
| `headshot_kills` | `INTEGER` | NN |
| `opening_kills` | `INTEGER` | NN |
| `opening_deaths` | `INTEGER` | NN |
| `grenades_thrown` | `INTEGER` | 可空 |
| `reported_adr` | `REAL` | 可空 |
| `kast_pct` | `REAL` | 可空 |
| `rating_3` | `REAL` | 可空 |
| `flash_assists` | `INTEGER` | 可空 |
| `stats_source` | `TEXT` | NN |
| `source_url` | `TEXT` | NN |
| `grenades_source_url` | `TEXT` | 可空 |

### players

| 字段 | 类型 | 标记 |
|---|---|---|
| `player_id` | `INTEGER` | PK1 |
| `nickname` | `TEXT` | NN |
| `country_or_region` | `TEXT` | 可空 |
| `current_team_id` | `INTEGER` | 可空 |
| `last_observed_team_id` | `INTEGER` | NN |
| `last_observed_date` | `TEXT` | NN |

### stages

| 字段 | 类型 | 标记 |
|---|---|---|
| `stage_id` | `INTEGER` | PK1 |
| `event_id` | `INTEGER` | NN |
| `name` | `TEXT` | NN |
| `format` | `TEXT` | NN |
| `display_order` | `INTEGER` | NN |
| `source_section` | `TEXT` | NN |
| `source_url` | `TEXT` | NN |

### teams

| 字段 | 类型 | 标记 |
|---|---|---|
| `team_id` | `INTEGER` | PK1 |
| `name` | `TEXT` | NN |
| `country_or_region` | `TEXT` | 可空 |
