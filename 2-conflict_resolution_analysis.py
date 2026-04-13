# %%
import altair as alt
import polars as pl

from src.data_processing import get_processed_data

"""
UN Case Study: Relationship Between Resolutions and Conflicts
------------------------------------------------------------
Findings and Conclusions:
1. Volume Correlation (0.55): There is a strong positive relationship between the 
   number of active conflicts and the volume of UN resolutions passed per year.
2. Voting Consensus (0.70): The UN shows higher voting agreement (percentage of 
   "YES" votes) during periods with more active conflicts. Note: calculation 
   now correctly excludes abstentions per UN rules.
3. Pass Rate Correlation (0.61): There is a strong positive correlation between 
   the number of conflicts and the percentage of resolutions that successfully pass.
4. Conflict Intensity (0.42): The total casualties of active conflicts also correlate 
   positively with resolution volume.
5. Importance Inverse Correlation (-0.47): Since 1983, as the number of conflicts 
   increases, the average "importance" of resolutions decreases, suggesting more 
   routine or incremental resolutions are passed during high-conflict periods.
"""

# %%
# Load and clean data using shared logic
resolutions, conflicts, _ = get_processed_data()

# %%
# 1. Additional task-specific cleaning
resolutions = resolutions.with_columns(
    [
        # Calculate voting agreement excluding abstentions per UN rules
        (pl.col("YES") / (pl.col("YES") + pl.col("NO"))).alias("yes_pct")
    ]
)

# %%
# 2. Expand Conflicts to Yearly Data
# Maps a conflict starting in 1950 and ending in 1953 to 4 separate rows (1950, 1951, 1952, 1953)
conf_yearly = (
    conflicts.with_columns(
        pl.struct(["Start", "End"])
        .map_elements(
            lambda x: list(range(x["Start"], x["End"] + 1)),
            return_dtype=pl.List(pl.Int64),
        )
        .alias("year")
    )
    .explode("year")
    .group_by("year")
    .agg(
        [
            pl.col("Conflict").count().alias("n_conflicts"),
            pl.col("Casualties").sum().alias("total_casualties"),
        ]
    )
    .sort("year")
)

# %%
# 3. Aggregate Resolutions Yearly
res_yearly = (
    resolutions.group_by("year")
    .agg(
        [
            pl.col("RCID").len().alias("resolution_count"),
            pl.col("yes_pct").mean().alias("avg_yes_pct"),
            pl.col("IMPORTAN").mean().alias("avg_importance"),
            pl.col("passed").mean().alias("avg_pass_rate"),
        ]
    )
    .sort("year")
)

# %%
# 4. Combine and Analyze Correlations
combined = res_yearly.join(conf_yearly, on="year", how="inner").sort("year")

print("--- Yearly Correlation Matrix ---")
correlations = combined.select(
    [
        pl.corr("n_conflicts", "resolution_count").alias("Conflicts vs Res Count"),
        pl.corr("n_conflicts", "avg_yes_pct").alias("Conflicts vs Voting Agreement"),
        pl.corr("n_conflicts", "avg_pass_rate").alias("Conflicts vs Pass Rate"),
        pl.corr("total_casualties", "resolution_count").alias(
            "Casualties vs Res Count"
        ),
        pl.corr("n_conflicts", "avg_importance").alias(
            "Conflicts vs Importance (All Time)"
        ),
    ]
)
print(correlations)


# %%
# Correlation for Importance since 1983 (when data starts)
imp_period = combined.filter(pl.col("year") >= 1983)
print("\n--- Importance Correlation (Post-1983) ---")
print(
    imp_period.select(
        pl.corr("n_conflicts", "avg_importance").alias("Conflicts vs Avg Importance")
    )
)

# %%
# 5. Visualizing the Relationships

# A. Volume Correlation: Active Conflicts vs UN Resolutions
# Dual-axis chart to show how resolution volume tracks conflict count
base = alt.Chart(combined).encode(x=alt.X("year:O", title="Year"))

line_conf = base.mark_line(color="#57A44C").encode(
    y=alt.Y(
        "n_conflicts:Q",
        title="Number of Active Conflicts",
        axis=alt.Axis(titleColor="#57A44C"),
    )
)

line_res = base.mark_line(color="#5276A7").encode(
    y=alt.Y(
        "resolution_count:Q",
        title="Number of UN Resolutions",
        axis=alt.Axis(titleColor="#5276A7"),
    )
)

volume_chart = (
    alt.layer(line_conf, line_res)
    .resolve_scale(y="independent")
    .properties(
        title="UN Resolution Volume vs. Active Conflicts Over Time",
        width=800,
        height=300,
    )
)

# B. Correlation Scatter Plot: Conflicts vs Resolution Count
scatter_volume = (
    alt.Chart(combined)
    .mark_circle(size=60)
    .encode(
        x=alt.X("n_conflicts:Q", title="Active Conflicts"),
        y=alt.Y("resolution_count:Q", title="Resolution Count"),
        tooltip=["year", "n_conflicts", "resolution_count"],
        color="year:Q",
    )
    .properties(
        title="Correlation: Resolution Count vs Conflict Volume", width=400, height=300
    )
)

# Add a regression line
regression_volume = scatter_volume.transform_regression(
    "n_conflicts", "resolution_count"
).mark_line(color="red")
scatter_chart = scatter_volume + regression_volume

# C. Correlation Scatter Plot: Conflicts vs Pass Rate
scatter_pass = (
    alt.Chart(combined)
    .mark_circle(size=60)
    .encode(
        x=alt.X("n_conflicts:Q", title="Active Conflicts"),
        y=alt.Y("avg_pass_rate:Q", title="Avg Pass Rate"),
        tooltip=["year", "n_conflicts", "avg_pass_rate"],
        color=alt.Color("year:Q", scale=alt.Scale(scheme="magma")),
    )
    .properties(
        title="Correlation: Pass Rate vs Conflict Volume", width=400, height=300
    )
)

regression_pass = scatter_pass.transform_regression(
    "n_conflicts", "avg_pass_rate"
).mark_line(color="blue")
pass_chart = scatter_pass + regression_pass

# D. Post-1983 Analysis: Conflict Volume vs Resolution Importance
# Specifically visualizing the inverse relationship (-0.47 correlation)
imp_base = (
    alt.Chart(imp_period)
    .encode(
        x=alt.X("n_conflicts:Q", title="Active Conflicts"),
        y=alt.Y("avg_importance:Q", title="Avg Resolution Importance (Post-1983)"),
        color=alt.Color("year:Q", scale=alt.Scale(scheme="viridis")),
        tooltip=["year", "n_conflicts", "avg_importance"],
    )
    .properties(
        title="Decreasing Importance with Increasing Conflicts (Post-1983)",
        width=400,
        height=300,
    )
)

imp_points = imp_base.mark_point()
imp_regression = imp_base.transform_regression(
    "n_conflicts", "avg_importance"
).mark_line(color="orange")
imp_chart = imp_points + imp_regression

# Combine charts for display
final_report = alt.vconcat(
    volume_chart, 
    alt.hconcat(scatter_chart, pass_chart),
    imp_chart
).resolve_scale(color="independent")

final_report.display() if hasattr(final_report, "display") else final_report

# %%
