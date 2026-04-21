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

# %%
"""
4. Which decade had the greatest number of resolutions proposed?
"""

# %%
"""
5. How many sessions had all the discussed resolutions passed? Which of these had the greatest number of important issues discussed?
"""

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
