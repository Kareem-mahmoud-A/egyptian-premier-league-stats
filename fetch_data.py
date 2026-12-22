"""
fetch_data.py - download the 2024-25 Egyptian Premier League results.

Where the data comes from
-------------------------
RSSSF (the Rec.Sport.Soccer Statistics Foundation) keeps one text page per
season with every match listed by round: home team, score, away team, with the
date above each group of matches. Their notice allows copying with
acknowledgement, so the page is quoted as the source in the README.

Page: https://www.rsssf.org/tablese/egy2025.html   (season 2024/25)
Scope: the regular stage only - rounds 1 to 17, 18 teams, every pair met once
       (153 matches). The season then splits into championship and relegation
       play-offs, which this project leaves out on purpose.

Run:  python fetch_data.py
Out:  data/epl_2024_25_regular_stage.csv
"""
import csv
import datetime as dt
import os
import re
import urllib.request

PAGE_URL = "https://www.rsssf.org/tablese/egy2025.html"
OUT = os.path.join("data", "epl_2024_25_regular_stage.csv")

# RSSSF shortens team names to fit the page. These are the full names.
TEAM_NAMES = {
    "Ahly": "Al Ahly",
    "Ceramica Cl": "Ceramica Cleopatra",
    "ENPPI": "ENPPI",
    "Ghazl Mehalla": "Ghazl El Mahalla",
    "Gouna": "El Gouna",
    "Haras Hodoud": "Haras El Hodoud",
    "Ismaily": "Ismaily",
    "Ittihad": "Al Ittihad",
    "Jaish": "Tala'ea El Gaish",
    "Masry": "Al Masry",
    "Modern Sport": "Modern Sport",
    "National Bank": "National Bank of Egypt",
    "Petrojet": "Petrojet",
    "Pharco": "Pharco",
    "Pyramids": "Pyramids",
    "Semouha": "Smouha",
    "ZED": "ZED",
    "Zamalek": "Zamalek",
}

# Matches from August to December belong to the first calendar year of the
# season, January to July to the second one.
SEASON_START_YEAR = 2024

DATE_LINE = re.compile(r"^\[([A-Z][a-z]{2}) (\d{1,2})\]$")
MATCH_LINE = re.compile(r"^(.+?)\s+(\d+)-(\d+)\s+(.+?)\s*$")
# One match was awarded by the league (written "awd" instead of a score).
AWARDED_LINE = re.compile(r"^(.+?)\s+awd\s+(.+?)\s+\[awarded (\d+)-(\d+)")
ROUND_LINE = re.compile(r"^Round (\d+)$")


def download_page(url):
    request = urllib.request.Request(url, headers={"User-Agent": "epl-stats-project/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        html = response.read().decode("utf-8", errors="replace")
    # The page is plain old HTML: drop the tags and the non-breaking spaces.
    text = re.sub(r"<[^>]+>", "", html).replace("&nbsp;", " ")
    return text.splitlines()


def parse_date(month_day, previous):
    """Turn '[Oct 30]' into a real date, rolling the year over in January."""
    month_name, day = month_day
    month = dt.datetime.strptime(month_name, "%b").month
    year = SEASON_START_YEAR if month >= 8 else SEASON_START_YEAR + 1
    date = dt.date(year, month, int(day))
    return date


def main():
    lines = download_page(PAGE_URL)

    matches = []
    round_number = None
    current_date = None

    for line in lines:
        line = line.rstrip()

        if line.strip() == "Playoff Stage":
            break  # the regular stage ends here

        round_match = ROUND_LINE.match(line.strip())
        if round_match:
            round_number = int(round_match.group(1))
            continue

        date_match = DATE_LINE.match(line.strip())
        if date_match:
            current_date = parse_date(date_match.groups(), current_date)
            continue

        if round_number is None or round_number > 17:
            continue

        # The page also prints the league table in the middle of the round list;
        # those rows look like matches, so skip anything that starts "1.Team".
        if re.match(r"^\s*\d+\.", line) or "Playoff" in line:
            continue

        awarded = AWARDED_LINE.match(line)
        if awarded:
            home, away, home_goals, away_goals = awarded.groups()
        else:
            match = MATCH_LINE.match(line)
            if not match:
                continue
            home, home_goals, away_goals, away = match.groups()
        if home not in TEAM_NAMES or away not in TEAM_NAMES:
            raise RuntimeError(f"unknown team name in: {line.strip()}")

        matches.append(
            {
                "date": current_date.isoformat() if current_date else "",
                "round": round_number,
                "home_team": TEAM_NAMES[home],
                "away_team": TEAM_NAMES[away],
                "home_goals": int(home_goals),
                "away_goals": int(away_goals),
            }
        )

    if len(matches) != 153:
        raise RuntimeError(f"expected 153 regular-stage matches, found {len(matches)}")

    os.makedirs("data", exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["date", "round", "home_team", "away_team", "home_goals", "away_goals"],
        )
        writer.writeheader()
        writer.writerows(matches)

    print(f"{len(TEAM_NAMES)} teams, {len(matches)} matches -> {OUT}")


if __name__ == "__main__":
    main()
