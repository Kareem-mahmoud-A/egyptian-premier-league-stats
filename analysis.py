"""
analysis.py - the analysis for the Egyptian Premier League project.

The question
------------
How big is home advantage in the Egyptian Premier League, and which teams'
seasons depended on it most?

Input:  data/epl_2024_25_regular_stage.csv   (153 matches, one row per match)
Output: outputs/table_2024_25.csv            (league table built from the results)
        outputs/home_away_summary.csv        (home vs away record per team)
        outputs/summary.md                   (the numbers quoted in the README)
        outputs/*.png                        (three charts)

Run:  python analysis.py
"""
import os

import matplotlib

matplotlib.use("Agg")  # we only save PNG files, so no screen is needed
import matplotlib.pyplot as plt
import pandas as pd

DATA = os.path.join("data", "epl_2024_25_regular_stage.csv")
OUT = "outputs"


def load_matches():
    """Read the match CSV and add the columns used everywhere else."""
    matches = pd.read_csv(DATA)
    matches["total_goals"] = matches["home_goals"] + matches["away_goals"]
    matches["result"] = "draw"
    matches.loc[matches["home_goals"] > matches["away_goals"], "result"] = "home win"
    matches.loc[matches["home_goals"] < matches["away_goals"], "result"] = "away win"
    return matches


def build_table(matches):
    """Build the league table straight from the results.

    Every match gives one row to the home team and one to the away team; stacking
    those rows and grouping by team is the whole trick.
    """
    home = pd.DataFrame(
        {
            "team": matches["home_team"],
            "scored": matches["home_goals"],
            "conceded": matches["away_goals"],
        }
    )
    away = pd.DataFrame(
        {
            "team": matches["away_team"],
            "scored": matches["away_goals"],
            "conceded": matches["home_goals"],
        }
    )
    rows = pd.concat([home, away], ignore_index=True)
    rows["win"] = (rows["scored"] > rows["conceded"]).astype(int)
    rows["draw"] = (rows["scored"] == rows["conceded"]).astype(int)
    rows["loss"] = (rows["scored"] < rows["conceded"]).astype(int)
    rows["points"] = rows["win"] * 3 + rows["draw"]

    table = (
        rows.groupby("team")
        .agg(
            played=("scored", "size"),
            wins=("win", "sum"),
            draws=("draw", "sum"),
            losses=("loss", "sum"),
            goals_for=("scored", "sum"),
            goals_against=("conceded", "sum"),
            points=("points", "sum"),
        )
        .reset_index()
    )
    table["goal_difference"] = table["goals_for"] - table["goals_against"]
    # Usual ranking: points, then goal difference, then goals scored.
    table = table.sort_values(
        ["points", "goal_difference", "goals_for"], ascending=False
    ).reset_index(drop=True)
    table.insert(0, "position", table.index + 1)
    return table


def home_away_split(matches):
    """One row per team: matches, wins, goals and points at home and away."""

    def side(frame, team_column, goals_for, goals_against):
        out = pd.DataFrame(
            {
                "team": frame[team_column],
                "goals_for": frame[goals_for],
                "goals_against": frame[goals_against],
            }
        )
        out["win"] = (out["goals_for"] > out["goals_against"]).astype(int)
        out["draw"] = (out["goals_for"] == out["goals_against"]).astype(int)
        out["points"] = out["win"] * 3 + out["draw"]
        return out.groupby("team").agg(
            matches=("points", "size"),
            wins=("win", "sum"),
            draws=("draw", "sum"),
            goals_for=("goals_for", "sum"),
            goals_against=("goals_against", "sum"),
            points=("points", "sum"),
        )

    home = side(matches, "home_team", "home_goals", "away_goals").add_prefix("home_")
    away = side(matches, "away_team", "away_goals", "home_goals").add_prefix("away_")
    split = home.join(away, how="outer")
    split["points_difference"] = split["home_points"] - split["away_points"]
    split["points_per_home_match"] = split["home_points"] / split["home_matches"]
    split["points_per_away_match"] = split["away_points"] / split["away_matches"]
    return split.sort_values("points_difference", ascending=False)


def main():
    os.makedirs(OUT, exist_ok=True)
    matches = load_matches()
    table = build_table(matches)
    split = home_away_split(matches)

    table.to_csv(os.path.join(OUT, "table_2024_25.csv"), index=False)
    split.to_csv(os.path.join(OUT, "home_away_summary.csv"))

    total_matches = len(matches)
    counts = matches["result"].value_counts()
    home_wins = int(counts.get("home win", 0))
    draws = int(counts.get("draw", 0))
    away_wins = int(counts.get("away win", 0))
    goals = int(matches["total_goals"].sum())
    home_goals = int(matches["home_goals"].sum())
    away_goals = int(matches["away_goals"].sum())

    home_points = int(split["home_points"].sum())
    away_points = int(split["away_points"].sum())

    summary = f"""# 2024-25 Egyptian Premier League - regular stage

Matches: {total_matches} (18 teams, every pair met once)
Goals: {goals} ({goals / total_matches:.2f} per match)
Home teams scored {home_goals}, away teams {away_goals}

## How matches ended

| Result | Matches | Share |
|---|---|---|
| Home win | {home_wins} | {home_wins / total_matches:.1%} |
| Draw | {draws} | {draws / total_matches:.1%} |
| Away win | {away_wins} | {away_wins / total_matches:.1%} |

- Points won by home teams: {home_points} ({home_points / total_matches:.2f} per match)
- Points won by away teams: {away_points} ({away_points / total_matches:.2f} per match)

## Teams that leaned on home form most (home points minus away points)

{split[["home_points", "away_points", "points_difference"]].head(5).to_string()}

## Table (top 6)

{table[["position", "team", "played", "wins", "draws", "losses", "goals_for", "goals_against", "goal_difference", "points"]].head(6).to_string(index=False)}
"""
    with open(os.path.join(OUT, "summary.md"), "w", encoding="utf-8") as handle:
        handle.write(summary)
    print(summary)

    # Chart 1: how the 153 matches ended.
    fig, ax = plt.subplots(figsize=(6, 4))
    values = [home_wins, draws, away_wins]
    ax.bar(["Home win", "Draw", "Away win"], values, color=["#1f77b4", "#999999", "#d62728"])
    ax.set_title("How 153 Egyptian Premier League matches ended (2024-25)")
    ax.set_ylabel("Matches")
    for index, value in enumerate(values):
        ax.text(index, value + 1, str(value), ha="center")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "results_split.png"), dpi=150)
    plt.close(fig)

    # Chart 2: goals per match.
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.hist(
        matches["total_goals"],
        bins=range(0, int(matches["total_goals"].max()) + 2),
        align="left",
        rwidth=0.85,
        color="#2ca02c",
    )
    ax.set_title("Goals per match")
    ax.set_xlabel("Goals in the match")
    ax.set_ylabel("Matches")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "goals_per_match.png"), dpi=150)
    plt.close(fig)

    # Chart 3: home vs away points for every team, sorted by the gap.
    ordered = split.sort_values("points_difference")
    fig, ax = plt.subplots(figsize=(8, 6))
    positions = range(len(ordered))
    ax.barh([p + 0.2 for p in positions], ordered["home_points"], height=0.4,
            label="Home points", color="#1f77b4")
    ax.barh([p - 0.2 for p in positions], ordered["away_points"], height=0.4,
            label="Away points", color="#ff7f0e")
    ax.set_yticks(list(positions))
    ax.set_yticklabels(ordered.index, fontsize=9)
    ax.set_xlabel("Points")
    ax.set_title("Points at home vs away, 2024-25 regular stage")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "home_vs_away_points.png"), dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
