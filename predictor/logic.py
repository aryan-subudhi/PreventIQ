import joblib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "ml" / "model.pkl"

model = joblib.load(MODEL_PATH)


def calculate_bmi(weight, height):
    h = height / 100
    return round(weight / (h * h), 2)


def predict_risk(data):
    bmi = calculate_bmi(data.weight, data.height)

    features = [[
        data.age,
        bmi,
        data.exercise_days,
        data.stress_level,
        data.sugar_intake,
        1 if data.family_history else 0
    ]]

    prediction = model.predict(features)[0]

    score = 20

    if bmi > 25:
        score += 15
    if bmi > 30:
        score += 10

    if data.exercise_days < 3:
        score += 10

    if data.stress_level > 6:
        score += 10

    if data.sugar_intake > 6:
        score += 15

    if data.family_history:
        score += 15

    if prediction == 1:
        score += 10

    diabetes = min(score, 100)

    bp = min(
        15 +
        (15 if data.stress_level > 6 else 0) +
        (10 if data.sleep_hours < 6 else 0) +
        (10 if data.smoking else 0) +
        (10 if bmi > 27 else 0),
        100
    )

    obesity = min(
        10 +
        (20 if bmi > 25 else 0) +
        (20 if bmi > 30 else 0) +
        (10 if data.exercise_days < 3 else 0),
        100
    )

    return {
        "bmi": bmi,
        "diabetes": diabetes,
        "bp": bp,
        "obesity": obesity
    }