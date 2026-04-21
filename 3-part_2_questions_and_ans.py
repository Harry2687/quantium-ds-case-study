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
"""

ans_5 = resolutions.group_by("SESSION").agg(
    pl.len().alias("total_resolutions"),
    pl.col("passed").sum().alias("passed_resolutions"),
    pl.col("IMPORTAN").sum().alias("n_important"),
).filter(pl.col("total_resolutions") == pl.col("passed_resolutions"))

ans_5a = len(ans_5)

ans_5b = ans_5.filter(pl.col("n_important") == pl.col("n_important").max()).select("SESSION").item()

print(f"Number of sessions with all discussed resolutions passed: {ans_5a}")
print(f"Session with greatest number of important issues discussed which also had all discussed resolutions passed: {ans_5b}")

# %%
"""
6. What has been the success rate of important issues compared to general issues? Based on your analysis of the data so far, what do you think could have driven this?
"""

# %%
"""
7. What is the longest time period in years for which no new member joined the United Nations since it was established?
"""

# %%
"""
8. What is the annualised growth rate in membership for the UN since it was established? What were the top 3 years with highest growth rate in membership?
"""

# %%
"""
9. Using this data, what attributes would you create to predict the likelihood of a successful resolution? What additional information would you request from the UN?
"""
