def calculate_bmi(weight, height):
    height_m = height / 100
    bmi = weight / (height_m ** 2)
    return round(bmi, 2)


def predict_risk(data):
    bmi = calculate_bmi(data.weight, data.height)

    diabetes = 0
    bp = 0
    obesity = 0

    # Diabetes Risk
    if data.family_history:
        diabetes += 25
    if data.sugar_intake >= 7:
        diabetes += 25
    if bmi > 27:
        diabetes += 20
    if data.exercise_days < 2:
        diabetes += 15
    if data.age > 45:
        diabetes += 15

    # Blood Pressure Risk
    if data.stress_level >= 7:
        bp += 30
    if data.sleep_hours < 6:
        bp += 25
    if data.smoking:
        bp += 20
    if bmi > 28:
        bp += 15
    if data.age > 40:
        bp += 10

    # Obesity Risk
    if bmi > 30:
        obesity += 50
    elif bmi > 25:
        obesity += 30

    if data.exercise_days < 2:
        obesity += 20

    if data.sugar_intake >= 7:
        obesity += 15

    return {
        "bmi": bmi,
        "diabetes": min(diabetes, 100),
        "bp": min(bp, 100),
        "obesity": min(obesity, 100)
    }