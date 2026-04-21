# Quantium Data Science Interview Cheat Sheet
*Focus: UN Case Study (Polars, Altair, Scikit-Learn)*

## 1. Data Manipulation (`polars`)
*Priority: Speed, Expressions, and Time-Series*

### Numeric & String Transformations
```python
import polars as pl

# Expressions & Column math
df = df.with_columns([
    (pl.col("YES") / (pl.col("YES") + pl.col("NO"))).alias("pass_rate"),
    pl.col("IMPORTAN").replace(".", None).cast(pl.Int64).fill_null(0),
    pl.col("Country").str.strip_chars().str.to_uppercase()
])

# Regex cleaning
df = df.with_columns(
    pl.col("Conflict").str.replace_all(r"(?i)\b(govt?|gvt)\.?\b", "Government")
)
```

### Advanced Joins (The "Power Moves")
```python
# Range Join (Events during a conflict window)
df.join_where(conflicts, 
    pl.col("year") >= pl.col("Start"), 
    pl.col("year") <= pl.col("End")
)

# ASOF Join (Closest match in the past/future - must be sorted)
# Use Case: Joining UN Membership count as of the resolution date
df.sort("DATE").join_asof(
    timeline.sort("Joined On"), 
    left_on="DATE", 
    right_on="Joined On", 
    strategy="backward" 
)
```

### Window Functions & Cumulative Metrics
```python
# Rolling/Partitioned Aggregations
df.with_columns([
    pl.col("YES").mean().over("SESSION").alias("session_avg_yes"),
    pl.col("passed").cast(pl.Int64).cum_sum().alias("total_passed_to_date")
])
```

---

## 2. Visualizations (`altair`)
*Priority: Declarative, Interactive, and Insight-driven*

```python
import altair as alt

# Line Chart (Trends)
line = alt.Chart(df).mark_line(point=True).encode(
    x='year:O', y='total_passed:Q', color='Region:N',
    tooltip=['year', 'total_passed']
).properties(title="UN Resolutions Over Time")

# Sorted Bar Chart (Categorical)
bars = alt.Chart(df).mark_bar().encode(
    x=alt.X('Category:N', sort='-y'),
    y='count():Q',
    color=alt.Color('Category:N', legend=None)
)

# Interactivity
(line + bars).interactive() 
```

---

## 3. Modeling & Validation (`scikit-learn`)
*Priority: Robust Evaluation and Feature Importance*

### Splits & Cross-Validation
```python
from sklearn.model_selection import train_test_split, KFold, cross_val_score
from sklearn.ensemble import RandomForestClassifier

# Stratify for categorical targets (like 'passed')
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y 
)

# K-Fold (Proves stability)
kf = KFold(n_splits=5, shuffle=True, random_state=42)
scores = cross_val_score(RandomForestClassifier(), X, y, cv=kf)
print(f"Mean Accuracy: {scores.mean():.2f}")
```

### Evaluation & Feature Importance
```python
from sklearn.metrics import classification_report, confusion_matrix

# 1. Full Report (Precision/Recall/F1)
print(classification_report(y_test, preds))

# 2. Feature Importance (Explain the 'Why')
import pandas as pd
importance = pd.Series(model.feature_importances_, index=X.columns).sort_values(ascending=False)
print("Top Predictors:\n", importance.head(5))
```

---

## 4. Interview Pro-Tips
- **Polars Advantages:** Mention it is multi-threaded, uses Apache Arrow for memory efficiency, and has a "Lazy" mode for query optimization (`scan_parquet` / `collect`).
- **Data Health:** Always verify joins (e.g., `df.null_count()`) to ensure no keys were lost.
- **Storytelling:** When showing a plot, explain the "So What?" (e.g., "The spike in 1991 correlates with the end of the Cold War").
