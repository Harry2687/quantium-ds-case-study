# %%
import polars as pl

from src.data_processing import get_members_timeline, get_processed_data

pl.Config.set_tbl_cols(-1)
pl.Config.set_tbl_rows(-1)
pl.Config.set_fmt_str_lengths(1000)

# %%
resolutions, conflicts, members = get_processed_data()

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
Join conflicts to resolutions
"""

resolutions_with_conflicts_map = (
    resolutions.join_where(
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

members_timeline = get_members_timeline(members)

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
).with_columns((pl.col("n_members") - pl.col("total_votes")).alias("diff")).sort("SESSION", "RCID")

mismatched_per_day = mismatching_votes_and_members.group_by("DATE").agg(pl.col("diff").mean())