# Project Mandates

- **Python Execution**: Always use `uv run python` to execute scripts or run interactive sessions.
- **Data Management**: Source data is located in `data/` (Excel files). Data cleaning is handled in-memory by `src/data_processing.py`.
- **Primary Libraries**: Utilize `polars` for data manipulation.
- **Visualizations**: Prefer `altair` for all data visualizations.
- **Exploratory Analysis**: Follow the numbering convention for exploratory scripts (e.g., `1-exploratory_analysis.py`).
- **Interactive Formatting**: Always use the VS Code interactive chunk format (`# %%`) to organize logic within analysis scripts.
