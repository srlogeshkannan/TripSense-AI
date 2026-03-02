# model.py

def evaluate_driver_behavior(data, driver_score, harsh_brakes,
                             rapid_accelerations, overspeed_count):

    alerts = []
    violation_occurred = False

    # Overspeed
    if data["speed"] > 100:
        overspeed_count += 1
        driver_score -= 2
        alerts.append("Overspeeding detected!")
        violation_occurred = True

    # Harsh braking
    if data["acceleration"] < -5:
        harsh_brakes += 1
        driver_score -= 3
        alerts.append("Harsh braking detected!")
        violation_occurred = True

    # Rapid acceleration
    if data["acceleration"] > 5:
        rapid_accelerations += 1
        driver_score -= 3
        alerts.append("Rapid acceleration detected!")
        violation_occurred = True

    # Recovery logic
    if not violation_occurred:
        driver_score += 1

    driver_score = max(0, min(100, driver_score))

    return driver_score, harsh_brakes, rapid_accelerations, overspeed_count, alerts


def predict_mechanical_risks(harsh_brakes, rapid_accelerations, overspeed_count):

    predicted_issues = []

    brake_risk = min(harsh_brakes * 10, 100)
    if brake_risk > 30:
        severity = "HIGH" if brake_risk > 60 else "MEDIUM"
        predicted_issues.append({
            "issue": "Brake Pad Wear Risk",
            "risk_percent": brake_risk,
            "severity": severity
        })

    engine_risk = min(overspeed_count * 8, 100)
    if engine_risk > 25:
        severity = "HIGH" if engine_risk > 60 else "MEDIUM"
        predicted_issues.append({
            "issue": "Engine Stress / Overheating Risk",
            "risk_percent": engine_risk,
            "severity": severity
        })

    transmission_risk = min(rapid_accelerations * 9, 100)
    if transmission_risk > 25:
        severity = "HIGH" if transmission_risk > 60 else "MEDIUM"
        predicted_issues.append({
            "issue": "Transmission Wear Risk",
            "risk_percent": transmission_risk,
            "severity": severity
        })

    return predicted_issues

