import requests
import numpy as np
import pandas as pd
import joblib

# ============================================================
# LOAD BOTH MODELS AND THEIR ENCODERS
# ============================================================

crop_model     = joblib.load('stacked_crop_model.joblib')
crop_scaler    = joblib.load('scaler.joblib')
crop_label_enc = joblib.load('label_encoder.joblib')

ferti_model    = joblib.load('fertilizer_crop_model.joblib')
ferti_scaler   = joblib.load('fertilizer_scaler.joblib')
ferti_label_enc= joblib.load('fertilizer_label_encoder.joblib')
ferti_crop_enc = joblib.load('fertilizer_crop_encoder.joblib')
ferti_soil_enc = joblib.load('fertilizer_soil_encoder.joblib')

# ============================================================
# KNOWN LABELS FROM FERTILIZER MODEL
# ============================================================

FERTILIZER_CROPS = list(ferti_crop_enc.classes_)
# ['Barley','Cotton','Ground Nuts','Maize','Millets',
#  'Oil seeds','Paddy','Pulses','Sugarcane','Tobacco','Wheat']

SOIL_TYPES = list(ferti_soil_enc.classes_)
# ['Black','Clayey','Loamy','Red','Sandy']

# Crop name mapping — maps crop model output to
# closest fertilizer model crop when exact match not found
CROP_MAPPING = {
    'rice':        'Paddy',
    'mango':       'Paddy',      # fallback — not in fertilizer dataset
    'grapes':      'Paddy',      # fallback
    'apple':       'Paddy',      # fallback
    'banana':      'Paddy',      # fallback
    'coconut':     'Paddy',      # fallback
    'papaya':      'Paddy',      # fallback
    'jute':        'Paddy',      # fallback
    'coffee':      'Paddy',      # fallback
    'cotton':      'Cotton',
    'maize':       'Maize',
    'wheat':       'Wheat',
    'sugarcane':   'Sugarcane',
    'lentil':      'Pulses',
    'chickpea':    'Pulses',
    'pigeonpeas':  'Pulses',
    'kidneybeans': 'Pulses',
    'mothbeans':   'Pulses',
    'mungbean':    'Pulses',
    'blackgram':   'Pulses',
    'muskmelon':   'Maize',
    'watermelon':  'Maize',
    'orange':      'Paddy',
    'pomegranate': 'Paddy',
    'barley':      'Barley',
}

def map_crop_for_fertilizer(crop_name: str) -> str:
    """
    Maps crop model output to fertilizer model's known crops.
    If exact match exists, use it. Otherwise use mapping table.
    """
    # Check direct match (case insensitive)
    for fc in FERTILIZER_CROPS:
        if crop_name.lower() == fc.lower():
            return fc

    # Use mapping table
    mapped = CROP_MAPPING.get(crop_name.lower())
    if mapped:
        print(f"Note: '{crop_name}' not in fertilizer dataset, "
              f"using '{mapped}' as closest match.")
        return mapped

    # Last fallback
    print(f"Warning: '{crop_name}' has no mapping, defaulting to 'Paddy'.")
    return 'Paddy'

# ============================================================
# FETCH WEATHER DATA
# ============================================================
WEATHER_API_KEY = "5e64f0a3a38245169c4142202261001"   # ✅ paste your real key

def get_weather_data(location: str):
    try:
        url = (f"http://api.weatherapi.com/v1/current.json"
               f"?key={WEATHER_API_KEY}&q={location}&aqi=no")
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        temperature = data['current']['temp_c']
        humidity    = data['current']['humidity']
        rainfall    = data['current']['precip_mm']
        print(f"Weather: Temp={temperature}C  Humidity={humidity}%  "
              f"Rainfall={rainfall}mm")
        return temperature, humidity, rainfall
    except Exception as e:
        print(f"Weather API error: {e}")
        return None, None, None
# ============================================================
# FETCH SOIL DATA
# ============================================================

# Default soil values for Uttarakhand regions
# Used as fallback when SoilGrids API is unavailable
UTTARAKHAND_SOIL_DEFAULTS = {
    'haridwar':  {'nitrogen': 55, 'ph': 7.2},
    'dehradun':  {'nitrogen': 48, 'ph': 6.8},
    'roorkee':   {'nitrogen': 52, 'ph': 7.0},
    'rishikesh': {'nitrogen': 45, 'ph': 6.9},
    'nainital':  {'nitrogen': 42, 'ph': 6.5},
    'default':   {'nitrogen': 50, 'ph': 6.8},  # generic Uttarakhand
}
def get_soil_data(latitude: float, longitude: float, location: str = ''):
    try:
        url = "https://rest.isric.org/soilgrids/v2.0/properties/query"
        params = {
            "lat":      latitude,
            "lon":      longitude,
            "property": ["nitrogen", "phh2o"],
            "depth":    "0-5cm",
            "value":    "mean"
        }
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        layers = data['properties']['layers']
        nitrogen, ph = 50, 6.8
        for layer in layers:
            raw = layer['depths'][0]['values']['mean']
            if layer['name'] == 'nitrogen':
                nitrogen = raw / 100 if raw else 50
            if layer['name'] == 'phh2o':
                ph = raw / 10 if raw else 6.8
        print(f"Soil (live API): Nitrogen={nitrogen}  pH={ph}")
        return nitrogen, ph, "live"           # ✅ added source flag

    except Exception as e:
        print(f"SoilGrids API unavailable ({e})")
        print("Using Uttarakhand regional defaults instead...")
        loc_key  = location.lower().strip()
        defaults = UTTARAKHAND_SOIL_DEFAULTS.get(
                       loc_key,
                       UTTARAKHAND_SOIL_DEFAULTS['default']
                   )
        nitrogen = defaults['nitrogen']
        ph       = defaults['ph']
        print(f"Soil (default): Nitrogen={nitrogen}  pH={ph}")
        return nitrogen, ph, "regional_default" 
# ============================================================
# CROP RECOMMENDATION
# ============================================================
def recommend_crop(N, P, K, temperature, humidity, ph, rainfall):
    # ✅ Use DataFrame to avoid feature names warning
    features = pd.DataFrame([[N, P, K, temperature, humidity, ph, rainfall]],
                             columns=['N','P','K','temperature',
                                      'humidity','ph','rainfall'])
    features_scaled   = crop_scaler.transform(features)
    predicted_encoded = crop_model.predict(features_scaled)
    crop_name         = crop_label_enc.inverse_transform(predicted_encoded)[0]
    print(f"Recommended Crop: {crop_name}")
    return crop_name

# ============================================================
# FERTILIZER RECOMMENDATION
# ============================================================
def recommend_fertilizer(temperature, humidity, moisture,
                          soil_type, crop_name, N, K, P):
    # Map crop to fertilizer model's known crops
    mapped_crop = map_crop_for_fertilizer(crop_name)

    soil_encoded = ferti_soil_enc.transform([soil_type])[0]
    crop_encoded = ferti_crop_enc.transform([mapped_crop])[0]

    features = pd.DataFrame(
        [[temperature, humidity, moisture,
          soil_encoded, crop_encoded, N, K, P]],
        columns=['Temparature','Humidity','Moisture',
                 'Soil_Type','Crop_Type','Nitrogen',
                 'Potassium','Phosphorous']
    )
    features_scaled   = ferti_scaler.transform(features)
    predicted_encoded = ferti_model.predict(features_scaled)
    fertilizer        = ferti_label_enc.inverse_transform(predicted_encoded)[0]
    print(f"Recommended Fertilizer: {fertilizer}")
    return fertilizer
def predict_auto(location, latitude, longitude,
                 P, K, moisture, soil_type):
    print("\n=== AUTO MODE ===")
    temperature, humidity, rainfall = get_weather_data(location)
    if temperature is None:
        return {"error": "Weather API failed. Check your API key."}

    N, ph, soil_source = get_soil_data(latitude, longitude, location)  # ✅

    crop       = recommend_crop(N, P, K, temperature, humidity, ph, rainfall)
    fertilizer = recommend_fertilizer(temperature, humidity, moisture,
                                       soil_type, crop, N, K, P)
    result = {
        "mode":        "auto",
        "location":    location,
        "temperature": temperature,
        "humidity":    humidity,
        "rainfall":    rainfall,
        "N": N, "P": P, "K": K, "ph": ph,
        "crop":        crop,
        "fertilizer":  fertilizer,
        "soil_source": soil_source            # ✅ now correctly shows source
    }
    print("\n=== RESULT ===\n", result)
    return result

## Overall Your Pipeline is Ready ✅

# ============================================================
# MANUAL MODE
# ============================================================
def predict_manual(N, P, K, temperature, humidity,
                   ph, rainfall, moisture, soil_type):
    print("\n=== MANUAL MODE ===")
    crop       = recommend_crop(N, P, K, temperature, humidity, ph, rainfall)
    fertilizer = recommend_fertilizer(temperature, humidity, moisture,
                                       soil_type, crop, N, K, P)
    result = {
        "mode": "manual",
        "N": N, "P": P, "K": K,
        "temperature": temperature, "humidity": humidity,
        "ph": ph, "rainfall": rainfall,
        "crop": crop, "fertilizer": fertilizer
    }
    print("\n=== RESULT ===\n", result)
    return result

# ============================================================
# TEST
# ============================================================
if __name__ == "__main__":

    # Test manual mode
    predict_manual(
        N=50, P=40, K=50,
        temperature=28.5, humidity=65,
        ph=6.5, rainfall=120,
        moisture=35, soil_type='Loamy'
    )

    # Test auto mode — paste your real API key above first!
    predict_auto(
        location  = 'Haridwar',
        latitude  = 29.9457,
        longitude = 78.1642,
        P=40, K=50,
        moisture=35,
        soil_type='Loamy'
    )