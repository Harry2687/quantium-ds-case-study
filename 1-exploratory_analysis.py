# %%
import polars as pl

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
