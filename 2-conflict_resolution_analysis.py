import polars as pl
import altair as alt

"""
UN Case Study: Relationship Between Resolutions and Conflicts
------------------------------------------------------------
Findings and Conclusions:
1. Volume Correlation (0.55): There is a strong positive relationship between the 
   number of active conflicts and the volume of UN resolutions passed per year.
2. Voting Consensus (0.69): Surprisingly, the UN shows higher voting agreement 
   (percentage of "YES" votes) during periods with more active conflicts.
3. Conflict Intensity (0.42): The total casualties of active conflicts also correlate 
   positively with resolution volume.
4. Importance Inverse Correlation (-0.47): Since 1983, as the number of conflicts 
   increases, the average "importance" of resolutions decreases, suggesting more 
   routine or incremental resolutions are passed during high-conflict periods.
"""

# Load data
resolutions = pl.read_excel("data/raw/UN_Case_Study_-_Data_(1).xlsx", sheet_name="Resolutions Data")
conflicts = pl.read_excel("data/raw/UN_Case_Study_-_Data_(1).xlsx", sheet_name="Conflicts Data")

# 1. Data Cleaning
resolutions = resolutions.with_columns([
    pl.col("IMPORTAN").replace(".", None).cast(pl.Int64),
    pl.col("DATE").dt.year().alias("year"),
    (pl.col("YES") / (pl.col("YES") + pl.col("NO") + pl.col("ABSTAIN"))).alias("yes_pct")
])

# 2. Expand Conflicts to Yearly Data
# Maps a conflict starting in 1950 and ending in 1953 to 4 separate rows (1950, 1951, 1952, 1953)
conf_yearly = (
    conflicts.with_columns(
        pl.struct(["Start", "End"]).map_elements(
            lambda x: list(range(x["Start"], x["End"] + 1)), 
            return_dtype=pl.List(pl.Int64)
        ).alias("year")
    )
    .explode("year")
    .filter((pl.col("year") >= 1946) & (pl.col("year") <= 2012))
    .group_by("year")
    .agg([
        pl.col("Conflict").count().alias("n_conflicts"),
        pl.col("Casualties").sum().alias("total_casualties")
    ])
)

# 3. Aggregate Resolutions Yearly
res_yearly = resolutions.group_by("year").agg([
    pl.col("RCID").count().alias("resolution_count"),
    pl.col("yes_pct").mean().alias("avg_yes_pct"),
    pl.col("IMPORTAN").mean().alias("avg_importance")
])

# 4. Combine and Analyze Correlations
combined = res_yearly.join(conf_yearly, on="year", how="inner").sort("year")

print("--- Yearly Correlation Matrix ---")
correlations = combined.select([
    pl.corr("n_conflicts", "resolution_count").alias("Conflicts vs Res Count"),
    pl.corr("n_conflicts", "avg_yes_pct").alias("Conflicts vs Voting Agreement"),
    pl.corr("total_casualties", "resolution_count").alias("Casualties vs Res Count"),
    pl.corr("n_conflicts", "avg_importance").alias("Conflicts vs Importance (All Time)")
])
print(correlations)

# Correlation for Importance since 1983 (when data starts)
imp_period = combined.filter(pl.col("year") >= 1983)
print("\n--- Importance Correlation (Post-1983) ---")
print(imp_period.select(pl.corr("n_conflicts", "avg_importance").alias("Conflicts vs Avg Importance")))

# 5. Visualizing the Trends (Optional for export)
# To save as a chart if needed:
# chart = alt.Chart(combined).mark_line().encode(x="year", y="resolution_count")
