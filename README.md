# Egyptian Premier League: how big is home advantage?

A small data project on one season of the Egyptian Premier League. It takes every
match result, rebuilds the league table from scratch, and then answers one question:

![Points per game at home against away.](outputs/home_vs_away_points.png)

*Points per game at home against away, from 153 matches.*

**How much does playing at home actually help in the Egyptian Premier League?**

## The short answer

In the 2024-25 regular stage, home teams took **1.42 points per match** and away
teams **1.27**. Out of 153 matches, 57 were won by the home team (37.3%), 47 were
drawn (30.7%) and 49 were won by the away team (32.0%).

That is a small home advantage: less than a fifth of a point per game. Egyptian
league matches are often played at a handful of stadiums with limited crowds, which
is one possible reason the effect is weak here.

The same code also rebuilds the league table from the results alone, and the table
it produces matches the official one exactly (Pyramids 42 points, Al Ahly 39,
Zamalek 32 ... down to Modern Sport on 9).

## The data

- **Source:** RSSSF, [Egypt 2024/25](https://www.rsssf.org/tablese/egy2025.html) -
  every match of the season listed by round, with the date, the home team and the score.
- **Scope:** the regular stage only - rounds 1 to 17, 18 teams, every pair met once,
  **153 matches**. The season then splits into championship and relegation play-offs;
  this project leaves those out on purpose so that every team has played the same
  number of games.
- **Included in the repo:** `data/epl_2024_25_regular_stage.csv`, so the analysis runs
  without downloading anything.
- **One note on the data:** one match (Modern Sport v Ismaily) was awarded 0-3 by the
  league rather than played out. It is counted as 0-3, which is how the official table
  counts it.

## How to run it

Windows, macOS or Linux, with Python 3.9 or newer:

```
pip install -r requirements.txt
python analysis.py
```

`analysis.py` prints the numbers and writes the charts and CSVs into `outputs/`.

To refresh the data from RSSSF (optional - the CSV is already in the repo):

```
python fetch_data.py
```

## What each file does

| File | What it does |
|---|---|
| `fetch_data.py` | Downloads the RSSSF season page, reads the round-by-round results, and writes the match CSV. Run it only if you want fresh data. |
| `data/epl_2024_25_regular_stage.csv` | The data: one row per match - date, round, home team, away team, score. |
| `analysis.py` | The analysis: builds the league table from the results, splits each team's record into home and away, prints the summary and saves the charts. |
| `outputs/table_2024_25.csv` | The league table rebuilt from the match results. |
| `outputs/home_away_summary.csv` | Per team: matches, wins, goals and points at home and away. |
| `outputs/summary.md` | The same numbers as above, in text form. |
| `outputs/*.png` | Three charts: how matches ended, goals per match, home vs away points per team. |

`outputs/table_2024_25.csv` is already tidy (one row per team, one column per stat),
so it can be loaded straight into Power BI for an interactive version of the same story.

## Method, in plain words

1. Read the match CSV into a pandas DataFrame and add a column for the match outcome.
2. Build the table: give each match one row to the home team and one to the away team,
   stack the two, group by team, and count wins, draws, losses, goals and points. Sort by
   points, then goal difference, then goals scored.
3. Do the same stacking again but keep the venue, which gives each team's home record
   and away record side by side.
4. Compare the points won at home with the points won away, both league-wide and per team.

## Results

```
Matches: 153 (18 teams, every pair met once)
Goals: 315 (2.06 per match)

Home win  57 (37.3%)
Draw      47 (30.7%)
Away win  49 (32.0%)

Points won by home teams: 218 (1.42 per match)
Points won by away teams: 194 (1.27 per match)
```

Teams whose season leaned most on home form (home points minus away points):
Haras El Hodoud +6, then ENPPI, Zamalek, Petrojet and Ismaily on +4 each.

## Notes

- The code is deliberately plain: no classes, no clever pandas tricks beyond a group-by,
  and comments on the parts that would otherwise need explaining.
- Charts are saved as PNG files instead of being shown on screen, so the script also runs
  on a machine with no display.
