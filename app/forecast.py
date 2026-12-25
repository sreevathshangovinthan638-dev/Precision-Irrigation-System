import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import mean_absolute_error


def train():
    d = pd.read_csv("moisture.csv").dropna()
    d.Date = pd.to_datetime(d.Date, format="%d/%m/%Y", errors="coerce")
    d = d.dropna()
    keys = ["ID", "Sublocation", "Crop", "Date"]
    d = d.groupby(keys, as_index=False)[["Value", "DAP"]].mean().sort_values(keys)
    future = d.groupby(keys[:-1]).shift(-1)
    d["target"] = future.Value
    d = d[(future.Date - d.Date).dt.days == 1]
    X = pd.DataFrame(
        dict(moisture=d.Value, day=d.DAP, potato=(d.Crop == "Potato").astype(int))
    )
    a, b = next(
        GroupShuffleSplit(n_splits=1, random_state=9, test_size=0.25).split(
            X, groups=d.ID
        )
    )
    results = {"Persistence": mean_absolute_error(d.target.iloc[b], X.moisture.iloc[b])}
    models = {
        "Ridge": Ridge(),
        "Forest": RandomForestRegressor(
            n_estimators=75, random_state=4, min_samples_leaf=4
        ),
    }
    for name, m in models.items():
        m.fit(X.iloc[a], d.target.iloc[a])
        results[name] = mean_absolute_error(d.target.iloc[b], m.predict(X.iloc[b]))
    return models, results, len(d)
