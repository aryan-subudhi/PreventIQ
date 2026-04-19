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

    diabetes_score = 20
    bp_score = 15
    obesity_score = 10

    explanations = []

    # Diabetes
    if data.sugar_intake > 6:
        diabetes_score += 15
        explanations.append("🍬 High sugar intake increased diabetes risk.")

    if data.family_history:
        diabetes_score += 15
        explanations.append("🧬 Family history increased diabetes risk.")

    if data.exercise_days < 3:
        diabetes_score += 10
        explanations.append("🏃 Low exercise increased diabetes risk.")

    if prediction == 1:
        diabetes_score += 10
        explanations.append("🤖 ML model detected additional diabetes risk factors.")

    # BP
    if data.stress_level > 6:
        bp_score += 20
        explanations.append("😰 High stress increased blood pressure risk.")

    if data.sleep_hours < 6:
        bp_score += 15
        explanations.append("😴 Low sleep increased blood pressure risk.")

    if data.smoking:
        bp_score += 10
        explanations.append("🚬 Smoking increased blood pressure risk.")

    # Obesity
    if bmi > 25:
        obesity_score += 20
        explanations.append("⚖️ Higher BMI increased obesity risk.")

    if bmi <= 25:
        explanations.append("✅ Healthy BMI reduced obesity risk.")

    if data.exercise_days < 3:
        obesity_score += 10
        explanations.append("🏃 Low activity increased obesity risk.")

    if data.exercise_days >= 4:
        explanations.append("💪 Regular exercise helped reduce risk.")

    if data.sleep_hours >= 7:
        explanations.append("🌙 Good sleep supported healthier outcomes.")

    diabetes = min(diabetes_score, 100)
    bp = min(bp_score, 100)
    obesity = min(obesity_score, 100)

    return {
        "bmi": bmi,
        "diabetes": diabetes,
        "bp": bp,
        "obesity": obesity,
        "explanations": explanations
    }