from flask import Flask, jsonify, request
from flask_cors import CORS
from model import evaluate_driver_behavior, predict_mechanical_risks
import random
import time
import threading

app = Flask(__name__)
CORS(app)

# -----------------------------
# GLOBAL TRIP STATE
# -----------------------------

trip_active = False
trip_data_log = []
driver_score = 100
harsh_brakes = 0
rapid_accelerations = 0
overspeed_count = 0
start_time = None


# -----------------------------
# HELPER FUNCTIONS
# -----------------------------

def generate_sensor_data():
    """Simulate realistic vehicle sensor data"""
    speed = random.randint(20, 130)
    rpm = random.randint(1000, 6000)
    engine_temp = random.randint(70, 115)
    acceleration = random.uniform(-8, 8)
    fuel_level = random.uniform(10, 100)

    return {
        "speed": speed,
        "rpm": rpm,
        "engine_temp": engine_temp,
        "acceleration": round(acceleration, 2),
        "fuel_level": round(fuel_level, 2)
    }


def evaluate_driver_behavior(data):
    global driver_score, harsh_brakes, rapid_accelerations, overspeed_count

    alerts = []
    violation_occurred = False

    # Overspeed detection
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

    # 🔥 NEW: Score Recovery Logic
    if not violation_occurred:
        driver_score += 1  # safe driving recovery

    # Keep score within 0-100
    if driver_score > 100:
        driver_score = 100
    if driver_score < 0:
        driver_score = 0

    return alerts


def predict_maintenance_risk(data):
    """
    Simple heuristic-based prediction.
    (In real version, replace with ML model)
    """

    risk = 0

    if data["engine_temp"] > 105:
        risk += 25

    if data["rpm"] > 5000:
        risk += 20

    if data["speed"] > 110:
        risk += 15

    risk += random.randint(0, 20)

    if risk > 100:
        risk = 100

    return risk


# -----------------------------
# ROUTES
# -----------------------------

@app.route("/")
def home():
    return jsonify({
        "message": "TripSense AI Backend Running 🚗",
        "status": "Healthy"
    })


@app.route("/start-trip", methods=["POST"])
def start_trip():
    global trip_active, trip_data_log, driver_score
    global harsh_brakes, rapid_accelerations, overspeed_count, start_time

    trip_active = True
    trip_data_log = []
    driver_score = 100
    harsh_brakes = 0
    rapid_accelerations = 0
    overspeed_count = 0
    start_time = time.time()

    print("START TRIP CALLED")
    print("Start time:", start_time)

    return jsonify({"message": "Trip started successfully!"})


@app.route("/stop-trip", methods=["POST"])
def stop_trip():
    global trip_active, start_time
    global harsh_brakes, rapid_accelerations, overspeed_count

    trip_active = False
    trip_duration = round(time.time() - start_time, 2) if start_time else 0

    print("Start time:", start_time)
    print("Current time:", time.time())
    print("Trip duration:", trip_duration)

    # 🔮 Predict Mechanical Risks
    predicted_issues = []

    # Brake wear risk
    brake_risk = min(harsh_brakes * 10, 100)
    if brake_risk > 30:
        severity = "HIGH" if brake_risk > 60 else "MEDIUM"
        predicted_issues.append({
            "issue": "Brake Pad Wear Risk",
            "risk_percent": brake_risk,
            "severity": severity
        })

    # Engine stress risk
    engine_risk = min(overspeed_count * 8, 100)
    if engine_risk > 25:
        severity = "HIGH" if engine_risk > 60 else "MEDIUM"
        predicted_issues.append({
            "issue": "Engine Stress / Overheating Risk",
            "risk_percent": engine_risk,
            "severity": severity
        })

    # Transmission risk
    transmission_risk = min(rapid_accelerations * 9, 100)
    if transmission_risk > 25:
        severity = "HIGH" if transmission_risk > 60 else "MEDIUM"
        predicted_issues.append({
            "issue": "Transmission Wear Risk",
            "risk_percent": transmission_risk,
            "severity": severity
        })

    # Fuel efficiency risk
    fuel_risk = min((overspeed_count + rapid_accelerations) * 5, 100)
    if fuel_risk > 20:
        severity = "HIGH" if fuel_risk > 60 else "MEDIUM"
        predicted_issues.append({
            "issue": "Fuel Efficiency Degradation",
            "risk_percent": fuel_risk,
            "severity": severity
        })

    summary = {
        "trip_duration_seconds": trip_duration,
        "final_driver_score": driver_score,
        "harsh_brakes": harsh_brakes,
        "rapid_accelerations": rapid_accelerations,
        "overspeed_count": overspeed_count,
        "total_data_points": len(trip_data_log),
        "predicted_issues": predicted_issues
    }

    return jsonify(summary)


@app.route("/live-data")
def live_data():
    global trip_active

    if not trip_active:
        return jsonify({"error": "Trip not started"}), 400

    data = generate_sensor_data()
    alerts = evaluate_driver_behavior(data)
    maintenance_risk = predict_maintenance_risk(data)

    full_data = {
        "sensor_data": data,
        "driver_score": driver_score,
        "alerts": alerts,
        "maintenance_risk_percent": maintenance_risk
    }

    trip_data_log.append(full_data)

    return jsonify(full_data)


@app.route("/trip-summary")
def trip_summary():
    return jsonify({
        "driver_score": driver_score,
        "harsh_brakes": harsh_brakes,
        "rapid_accelerations": rapid_accelerations,
        "overspeed_count": overspeed_count,
        "total_records": len(trip_data_log)
    })


# -----------------------------
# MAIN
# -----------------------------

if __name__ == "__main__":
    app.run(debug=True)