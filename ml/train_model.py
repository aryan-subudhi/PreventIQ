import pandas as pd
import numpy as np
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

np.random.seed(42)

rows = 500

data = pd.DataFrame({
    "age": np.random.randint(18, 70, rows),
    "bmi": np.random.uniform(18, 35, rows),
    "exercise": np.random.randint(0, 7, rows),
    "stress": np.random.randint(1, 10, rows),
    "sugar": np.random.randint(1, 10, rows),
    "family": np.random.randint(0, 2, rows),
})

data["risk"] = (
    (data["bmi"] > 28).astype(int) +
    (data["exercise"] < 2).astype(int) +
    (data["stress"] > 7).astype(int) +
    (data["sugar"] > 7).astype(int) +
    (data["family"] == 1).astype(int)
)

data["risk"] = data["risk"].apply(lambda x: 1 if x >= 2 else 0)

X = data[["age", "bmi", "exercise", "stress", "sugar", "family"]]
y = data["risk"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

model = RandomForestClassifier()
model.fit(X_train, y_train)

joblib.dump(model, "ml/model.pkl")

print("Model saved as ml/model.pkl")