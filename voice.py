def calculate_score(traffic_level, pothole_detected, drowsy):

    score = 100

    # 🚦 Traffic impact
    if "HIGH" in traffic_level:
        score -= 30
    elif "MEDIUM" in traffic_level:
        score -= 15

    # 🚧 Pothole impact
    if pothole_detected:
        score -= 20

    # 😴 Drowsiness impact
    if drowsy:
        score -= 40

    # clamp score
    if score < 0:
        score = 0

    # ------------------------
    # CATEGORY
    # ------------------------
    if score >= 80:
        status = "🟢 Safe Driving"
        advice = "Excellent driving conditions"
    elif score >= 50:
        status = "🟡 Moderate Risk"
        advice = "Be cautious"
    else:
        status = "🔴 High Risk"
        advice = "Drive carefully / take break"

    return score, status, advice