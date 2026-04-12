# %%
import polars as pl

pl.Config.set_tbl_cols(-1)
pl.Config.set_tbl_rows(-1)
pl.Config.set_fmt_str_lengths(1000)

# %%
resolutions = pl.read_excel(
    "data/raw/UN_Case_Study_-_Data_(1).xlsx", sheet_name="Resolutions Data"
)
conflicts = pl.read_excel(
    "data/raw/UN_Case_Study_-_Data_(1).xlsx", sheet_name="Conflicts Data"
)
members = pl.read_excel(
    "data/raw/UN_Case_Study_-_Data_(1).xlsx", sheet_name="UN Members Data"
)

# %%
"""
Data validation
"""

# Inspect schemas and null values
for name, df in [
    ("Resolutions", resolutions),
    ("Conflicts", conflicts),
    ("Members", members),
]:
    print(f"\n--- {name} Data ---")
    print(f"Schema: {df.schema}")
    print(f"Null counts:\n{df.null_count()}")

# Check for duplicate conflict names (probably indicating different phases or regions)
conflict_dupes = conflicts.filter(pl.col("Conflict").is_duplicated()).sort("Conflict")
if not conflict_dupes.is_empty():
    print("\nWarning: Duplicate conflict names found:")
    print(conflict_dupes)


# %%
"""
Data cleaning
"""

# Clean resolutions
resolutions = resolutions.with_columns(
    # Convert "." in IMPORTAN to null and cast to Int64
    pl.col("IMPORTAN").replace(".", None).cast(pl.Int64)
)

# Clean conflicts
conflicts = conflicts.with_columns(
    pl.col("Conflict")
    .str.strip_chars()
    .str.replace_all(r"(?i)\b(govt?|gvt)\.?\b", "Government")
    .str.to_titlecase()
)

# Clean members
members = members.with_columns(
    # Remove "[note n]" from Country
    pl.col("Country").str.replace_all(r"\[.*?\]", "").str.strip_chars()
)

# %%
"""
Join conflicts to resolutions
"""

resolutions_with_conflicts_map = (
    resolutions.with_columns(pl.col("DATE").dt.year().alias("year"))
    .join_where(
        conflicts, pl.col("year") <= pl.col("End"), pl.col("year") >= pl.col("Start")
    )
    .group_by("SESSION", "RCID")
    .len()
    .rename({"len": "n_conflicts"})
    .sort("SESSION", "RCID")
)

resolutions_with_conflicts = resolutions.join(
    resolutions_with_conflicts_map, on=["SESSION", "RCID"], how="left"
).with_columns(
    pl.when(pl.col("n_conflicts").is_null())
    .then(0)
    .otherwise(pl.col("n_conflicts"))
    .alias("n_conflicts")
)

"""
Join number of members to resolutions
"""

members_timeline = (
    members.group_by("Joined On")
    .len()
    .sort("Joined On")
    .with_columns(pl.col("len").cum_sum().alias("n_members"))
    .select("Joined On", "n_members")
)

resolutions_with_member_count = (
    resolutions_with_conflicts.sort("DATE")
    .join_asof(
        members_timeline, left_on="DATE", right_on="Joined On", strategy="backward"
    )
    .drop("Joined On")
)

# %%
"""
Why is total votes different to number of members?
"""

mismatching_votes_and_members = resolutions_with_member_count.with_columns(
    (pl.col("ABSTAIN") + pl.col("YES") + pl.col("NO")).alias("total_votes")
).filter(pl.col("n_members") != pl.col("total_votes"))
