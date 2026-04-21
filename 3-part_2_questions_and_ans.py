# %%
"""
Imports
"""

import polars as pl
from src.data_processing import get_members_timeline, get_processed_data

# %%
"""
Load processed data
"""

resolutions, conflicts, members = get_processed_data()
members_timeline = get_members_timeline(members)

# %%
"""
1. Which conflict resulted in the greatest number of casualties in the history of the UN?

AI Usage: None
"""

ans_1 = (
    conflicts.filter(pl.col("Start") >= 1946)
    .sort(pl.col("Casualties"), descending=True)
    .head(1)
    .select("Conflict")
    .item()
)

ans_1

# %%
"""
2. List the conflicts that are sitting in the top 5% by yearly casualties in the history of the UN.

AI Usage: Used for quantile calculation
"""

ans_2 = (
    conflicts.filter(pl.col("Start") >= 1946)
    .with_columns(
        (pl.col("Casualties") / pl.col("duration_years")).alias("yearly_casualties")
    )
    .filter(pl.col("yearly_casualties") >= pl.col("yearly_casualties").quantile(0.95))
    .sort("yearly_casualties", descending=True)
    .get_column("Conflict")
    .to_list()
)

ans_2

# %%
"""
3. How would you estimate the proportion of historical conflicts that could be referred to as ‘civil war’?

AI Usage: Asked for general approach and implementation
"""

# Methodology:
# We estimate 'civil wars' by searching for keywords in the 'Conflict' names that
# signify internal strife, rebellions, or revolutions.
# While this is an approximation (as it relies on naming conventions),
# it captures the majority of intrastate conflicts.

civil_war_keywords = [
    "civil war",
    "rebellion",
    "insurrection",
    "revolution",
    "uprising",
    "revolt",
    "coup",
    "insurgency",
    "unrest",
    "rising",
    "guerrilla",
    "resistance",
    "internal",
    "civil conflict",
    "mutiny",
    "takeover",
]
civil_war_regex = r"(?i)" + "|".join(civil_war_keywords)

# We also include patterns like "vs ... Government" or "vs ... Rebels" which often imply internal conflict
vs_regex = r"(?i)vs.*(Government|Rebels|Army|Factions)"

civil_war_matches = conflicts.filter(
    pl.col("Conflict").str.contains(civil_war_regex)
    | pl.col("Conflict").str.contains(vs_regex)
)

ans_3 = len(civil_war_matches) / len(conflicts)

print(f"Estimated proportion of civil wars: {ans_3:.2%}")

# %%
"""
4. Which decade had the greatest number of resolutions proposed?

AI Usage: Used for decade calculation
"""

ans_4 = (
    resolutions.with_columns(((pl.col("year") // 10) * 10).alias("decade"))
    .group_by("decade")
    .len()
    .sort("len", descending=True)
    .head(1)
    .select("decade")
    .item()
)

print(f"Decade with the most resolutions: {ans_4}s")

# %%
"""
5. How many sessions had all the discussed resolutions passed? Which of these had the greatest number of important issues discussed?

AI Usage: None
"""

ans_5 = (
    resolutions.group_by("SESSION")
    .agg(
        pl.len().alias("total_resolutions"),
        pl.col("passed").sum().alias("passed_resolutions"),
        pl.col("IMPORTAN").sum().alias("n_important"),
    )
    .filter(pl.col("total_resolutions") == pl.col("passed_resolutions"))
)

ans_5a = len(ans_5)

ans_5b = (
    ans_5.filter(pl.col("n_important") == pl.col("n_important").max())
    .select("SESSION")
    .item()
)

print(f"Number of sessions with all discussed resolutions passed: {ans_5a}")
print(
    f"Session with greatest number of important issues discussed which also had all discussed resolutions passed: {ans_5b}"
)

# %%
"""
6. What has been the success rate of important issues compared to general issues? Based on your analysis of the data so far, what do you think could have driven this?

AI Usage: None

Why does important issues have lower success rate compared to general?
- Higher yes votes required so all things being equal this would mean a lower pass rate.
- Important issues are more likely to have a large impact on voting countries so they're more likely to vote conservatively.
"""

ans_6 = (
    resolutions.filter(pl.col("IMPORTAN_ORIG") != ".")
    .group_by("IMPORTAN")
    .agg(
        pl.col("passed").mean().alias("success_rate"),
        pl.len().alias("total_count"),
    )
    .sort("IMPORTAN")
)

rate_general = ans_6.filter(pl.col("IMPORTAN") == 0).select("success_rate").item()
rate_important = ans_6.filter(pl.col("IMPORTAN") == 1).select("success_rate").item()

print(f"Success rate (General Issues): {rate_general:.2%}")
print(f"Success rate (Important Issues): {rate_important:.2%}")

# %%
"""
7. What is the longest time period in years for which no new member joined the United Nations since it was established?

AI Usage: Used for diff calculation
"""

unique_join_dates = members.select("Joined On").unique().sort("Joined On")
max_gap_days = (
    unique_join_dates.select(pl.col("Joined On").diff().alias("gap"))
    .drop_nulls()
    .select(pl.col("gap").dt.total_days())
    .max()
    .item()
)
ans_7 = max_gap_days / 365.25

print(f"Longest time period with no new members: {ans_7:.2f} years")

# %%
"""
8. What is the annualised growth rate in membership for the UN since it was established? What were the top 3 years with highest growth rate in membership?

AI Usage: Used for quick implementation of formula
"""

# CAGR calculation: (Final / Initial) ^ (1 / Years) - 1
# Baseline: First join event on Oct 24, 1945
n_initial = len(members.filter(pl.col("Joined On") == pl.date(1945, 10, 24)))
n_final = len(members)
start_date = members["Joined On"].min()
end_date = members["Joined On"].max()
n_years = (end_date - start_date).days / 365.25

ans_8a = (n_final / n_initial) ** (1 / n_years) - 1

# Top 3 years by growth rate (new members / start of year members)
# We calculate the growth rate for each calendar year
yearly_growth = (
    members.with_columns(pl.col("Joined On").dt.year().alias("year"))
    .group_by("year")
    .len()
    .sort("year")
    .with_columns(pl.col("len").cum_sum().alias("cum_members"))
    .with_columns(pl.col("cum_members").shift(1).alias("start_members"))
    .with_columns((pl.col("len") / pl.col("start_members")).alias("growth_rate"))
    .filter(
        pl.col("start_members") > 0
    )  # Exclude establishment year (1945) as baseline
    .sort("growth_rate", descending=True)
)

ans_8b = yearly_growth.head(3).get_column("year").to_list()

print(f"Annualised growth rate (CAGR): {ans_8a:.2%}")
print(f"Top 3 years with highest growth rate: {ans_8b}")

# %%
"""
9. Using this data, what attributes would you create to predict the likelihood of a successful resolution? What additional information would you request from the UN?

Observation: General resolutions (IMPORTAN=0) have a 100% historical pass rate. The model should therefore focus on 'Important Issues' or predicting 'Friction' (narrow margins/abstentions) rather than just binary success.

Leveraging Textual Data (SHORT & DESCR):
- Tone Analysis: Identify "strong" vs. "soft" diplomatic language. Words like 'condemn', 'sanction', or 'deplore' indicate high-friction resolutions.
- Topic Clustering: Resolutions mentioning specific high-conflict entities (e.g., 'Israel', 'Nuclear', 'Apartheid') or specific regions (e.g., 'Middle East') are statistically more likely to be contested.
- Complexity Score: Character length or number of clauses in the 'descr' can proxy for the complexity of the compromise required.
"""

# Attributes to Create:
# 1. 'n_conflicts': Number of active global conflicts at the time of the vote (proxy for global tension).
# 2. 'conflict_intensity': Total casualties from active conflicts in that year.
# 3. 'n_members': Total UN membership at the time (affects the denominator for 2/3 majority).
# 4. 'is_controversial_tone': Boolean based on presence of strong action keywords in 'descr'.
# 5. 'subject_cluster': Categorize based on keywords (e.g., 'Human Rights', 'Arms Control', 'Middle East').
# 6. 'proposer_historical_success': The proposer country's historical success rate for similar 'Important' issues.

# Additional Information Requested:
# 1. Sponsoring Countries: Knowing which other nations co-sponsored the resolution (indicates broad support).
# 2. Full Resolution Text: For deeper NLP to identify specific binding vs. non-binding clauses.
# 3. Security Council Vetoes: Whether the resolution was previously blocked in the Security Council.
# 4. Economic Indicators: Proposing country's GDP and military spending relative to the global average.
# 5. Delegate Attendance: Percentage of members present for the vote (boycotts are strong failure predictors).

# Implementation of core features:
controversial_keywords = [
    "condemn",
    "demand",
    "sanction",
    "deplore",
    "violation",
    "illegal",
]
controversial_regex = r"(?i)" + "|".join(controversial_keywords)

resolutions_with_features = (
    resolutions.join_where(
        conflicts, pl.col("year") <= pl.col("End"), pl.col("year") >= pl.col("Start")
    )
    .group_by("SESSION", "RCID")
    .agg(
        pl.len().alias("n_conflicts"),
        pl.col("Casualties").sum().alias("global_casualty_burden"),
    )
    .join(resolutions, on=["SESSION", "RCID"], how="right")
    .with_columns(
        pl.col("n_conflicts").fill_null(0),
        pl.col("global_casualty_burden").fill_null(0),
        pl.col("DESCR")
        .str.contains(controversial_regex)
        .alias("is_controversial_tone"),
    )
)

# Join member count at time of vote
resolutions_with_features = (
    resolutions_with_features.sort("DATE")
    .join_asof(
        members_timeline, left_on="DATE", right_on="Joined On", strategy="backward"
    )
    .drop("Joined On")
)

# Preview features for modeling
print(
    resolutions_with_features.select(
        [
            "RCID",
            "IMPORTAN",
            "is_controversial_tone",
            "n_conflicts",
            "n_members",
            "passed",
        ]
    ).head()
)


# %%
