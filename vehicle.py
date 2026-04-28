def get_recommendation(traffic, pothole, drowsy, speed):

    messages = []

    # 🚦 Traffic logic
    if "HIGH" in traffic:
        messages.append("🚨 Heavy traffic detected → consider alternate route")
    elif "MEDIUM" in traffic:
        messages.append("⚠️ Moderate traffic → drive carefully")
    else:
        messages.append("✅ Traffic is smooth")

    # 🚧 Pothole logic
    if pothole:
        messages.append("🚧 Pothole detected → reduce speed")

    # 😴 Drowsiness logic
    if drowsy:
        messages.append("😴 Driver drowsy → take a break immediately")

    # 🚗 Speed logic
    if speed > 80:
        messages.append("⚠️ High speed → risk of accident")
    elif speed < 30:
        messages.append("ℹ️ Very slow → check traffic conditions")

    # FINAL DECISION
    if drowsy:
        final = "🔴 STOP DRIVING"
    elif "HIGH" in traffic and pothole:
        final = "🟠 High Risk → Drive very carefully"
    else:
        final = "🟢 Safe to continue"

    return messages, final