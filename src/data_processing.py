import polars as pl

DEFAULT_DATA_PATH = "data/raw/UN_Case_Study_-_Data_(1).xlsx"


def load_raw_data(file_path: str = DEFAULT_DATA_PATH):
    """Loads raw Excel sheets into Polars DataFrames."""
    resolutions = pl.read_excel(file_path, sheet_name="Resolutions Data")
    conflicts = pl.read_excel(file_path, sheet_name="Conflicts Data")
    members = pl.read_excel(file_path, sheet_name="UN Members Data")
    return resolutions, conflicts, members


def clean_resolutions(df: pl.DataFrame) -> pl.DataFrame:
    """Standard cleaning for Resolutions data."""
    return (
        df.with_columns(
            [
                # Convert "." in IMPORTAN to null and cast to Int64
                pl.col("IMPORTAN").replace(".", None).cast(pl.Int64),
                # Add year for easier filtering/joining
                pl.col("DATE").dt.year().alias("year"),
            ]
        )
        .with_columns(
            # Calculate if resolution passed based on simple or 2/3 majority
            # Abstentions are removed from the total majority percentage
            pl.when(pl.col("IMPORTAN") == 1)
            .then(pl.col("YES") / (pl.col("YES") + pl.col("NO")) >= 2 / 3)
            .otherwise(pl.col("YES") / (pl.col("YES") + pl.col("NO")) > 0.5)
            .fill_null(False)
            .alias("passed")
        )
    )


def clean_conflicts(df: pl.DataFrame) -> pl.DataFrame:
    """Standard cleaning for Conflicts data."""
    return df.with_columns(
        pl.col("Conflict")
        .str.strip_chars()
        .str.replace_all(r"(?i)\b(govt?|gvt)\.?\b", "Government")
        .str.to_titlecase()
    )


def clean_members(df: pl.DataFrame) -> pl.DataFrame:
    """Standard cleaning for Members data."""
    return df.with_columns(
        # Remove "[note n]" from Country
        pl.col("Country").str.replace_all(r"\[.*?\]", "").str.strip_chars()
    )


def get_processed_data(file_path: str = DEFAULT_DATA_PATH):
    """Returns all three cleaned DataFrames."""
    resolutions, conflicts, members = load_raw_data(file_path)

    return (
        clean_resolutions(resolutions),
        clean_conflicts(conflicts),
        clean_members(members),
    )


def get_members_timeline(members: pl.DataFrame) -> pl.DataFrame:
    """Computes cumulative UN membership count over time."""
    return (
        members.group_by("Joined On")
        .len()
        .sort("Joined On")
        .with_columns(pl.col("len").cum_sum().alias("n_members"))
        .select("Joined On", "n_members")
    )
