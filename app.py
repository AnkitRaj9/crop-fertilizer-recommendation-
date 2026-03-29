# app.py
# Flask API — wraps the pipeline into endpoints for Flutter

from flask import Flask, request, jsonify
from pipeline import predict_manual, predict_auto
from flask_cors import CORS


app = Flask(__name__)
CORS(app)


# ============================================================
# HEALTH CHECK — test if server is running
# ============================================================
@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "status":  "running",
        "message": "Crop & Fertilizer Recommendation API is live!"
    })

# ============================================================
# ENDPOINT 1 — MANUAL MODE
# POST /predict-manual
# ============================================================
@app.route('/predict-manual', methods=['POST'])
def predict_manual_route():
    try:
        data = request.get_json()

        # Validate all required fields are present
        required = ['N','P','K','temperature','humidity',
                    'ph','rainfall','moisture','soil_type']
        missing = [f for f in required if f not in data]
        if missing:
            return jsonify({
                "error":   "Missing fields",
                "missing": missing
            }), 400

        result = predict_manual(
            N           = float(data['N']),
            P           = float(data['P']),
            K           = float(data['K']),
            temperature = float(data['temperature']),
            humidity    = float(data['humidity']),
            ph          = float(data['ph']),
            rainfall    = float(data['rainfall']),
            moisture    = float(data['moisture']),
            soil_type   = str(data['soil_type'])
        )
        return jsonify(result), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================
# ENDPOINT 2 — AUTO MODE
# POST /predict-auto
# ============================================================
@app.route('/predict-auto', methods=['POST'])
def predict_auto_route():
    try:
        data = request.get_json()

        # Validate required fields
        required = ['location','latitude','longitude',
                    'P','K','moisture','soil_type']
        missing = [f for f in required if f not in data]
        if missing:
            return jsonify({
                "error":   "Missing fields",
                "missing": missing
            }), 400

        result = predict_auto(
            location  = str(data['location']),
            latitude  = float(data['latitude']),
            longitude = float(data['longitude']),
            P         = float(data['P']),
            K         = float(data['K']),
            moisture  = float(data['moisture']),
            soil_type = str(data['soil_type'])
        )

        # Check if weather API failed
        if "error" in result:
            return jsonify(result), 503

        return jsonify(result), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================
# ENDPOINT 3 — GET VALID OPTIONS
# GET /options
# Flutter uses this to populate dropdowns
# ============================================================
@app.route('/options', methods=['GET'])
def get_options():
    return jsonify({
        "soil_types": ['Black','Clayey','Loamy','Red','Sandy'],
        "locations": {
            "Haridwar":  {"lat": 29.9457, "lon": 78.1642},
            "Dehradun":  {"lat": 30.3165, "lon": 78.0322},
            "Roorkee":   {"lat": 29.8543, "lon": 77.8880},
            "Rishikesh": {"lat": 30.0869, "lon": 78.2676},
            "Nainital":  {"lat": 29.3919, "lon": 79.4542},
            "Mussoorie": {"lat": 30.4598, "lon": 78.0664},
            "Almora":    {"lat": 29.5971, "lon": 79.6591},
            "Haldwani":  {"lat": 29.2183, "lon": 79.5130},
        }
    })


# ============================================================
# RUN SERVER
# ============================================================
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)


