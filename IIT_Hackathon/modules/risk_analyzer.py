import numpy as np
from config import Config

def calculate_risk_score(asteroid):
    """
    Calculate comprehensive risk score for an asteroid
    """
    try:
        # Extract parameters
        speed = asteroid['relative_velocity_kms']
        diameter = asteroid['diameter_avg_m']  # in meters
        distance = asteroid['miss_distance_km']  # in km
        # Normalize parameters (0 to 1 scale)
        # Higher speed = more dangerous
        speed_norm = min(speed / 50, 1.0)  # Cap at 50 km/s
        # Larger diameter = more dangerous
        diameter_norm = min(diameter / 1000, 1.0)  # Cap at 1000m
        # Closer distance = more dangerous (inverse relationship)
        distance_norm = 1 - min(distance / Config.CRITICAL_DISTANCE_KM, 1.0)
        # Calculate base risk score
        base_score = (speed_norm * 0.4 + diameter_norm * 0.4 + distance_norm * 0.2)
        # Apply hazard multiplier
        if asteroid.get('is_potentially_hazardous', False):
            base_score *= 1.5
        # Apply orbit class multiplier
        orbit_class = asteroid.get('orbit_class_type', '')
        if orbit_class in ['APO', 'ATE']:  # Apollo, Aten asteroids (Earth-crossing)
            base_score *= 1.3
        elif orbit_class == 'AMO':  # Amor asteroids (Earth-approaching)
            base_score *= 1.1
        # Ensure score is between 0 and 1
        risk_score = min(max(base_score, 0), 1)
        return round(risk_score, 4)
    except Exception as e:
        print(f"Error calculating risk score: {e}")
        return 0.0

def categorize_risk(risk_score, asteroid):
    """
    Categorize asteroid risk level
    """
    if risk_score >= Config.RISK_THRESHOLDS['CRITICAL']:
        return 'CRITICAL'
    elif risk_score >= Config.RISK_THRESHOLDS['HIGH']:
        return 'HIGH'
    elif risk_score >= Config.RISK_THRESHOLDS['MEDIUM']:
        return 'MEDIUM'
    else:
        return 'LOW'

def get_risk_color(risk_level):
    """Get color code for risk level"""
    colors = {
        'LOW': '#10B981',      # Green
        'MEDIUM': '#F59E0B',   # Yellow
        'HIGH': '#EF4444',     # Red
        'CRITICAL': '#7C3AED'  # Purple
    }
    return colors.get(risk_level, '#6B7280')

def analyze_asteroid_threat(asteroid):
    """
    Comprehensive threat analysis
    """
    risk_score = calculate_risk_score(asteroid)
    risk_level = categorize_risk(risk_score, asteroid)
    # Add risk data to asteroid
    asteroid['risk_score'] = risk_score
    asteroid['risk_level'] = risk_level
    asteroid['risk_color'] = get_risk_color(risk_level)
    # Generate threat description
    asteroid['threat_description'] = generate_threat_description(asteroid, risk_level)
    return asteroid

def generate_threat_description(asteroid, risk_level):
    """Generate human-readable threat description"""
    speed = asteroid['relative_velocity_kms']
    diameter = asteroid['diameter_avg_m']
    distance = asteroid['miss_distance_km']
    descriptions = {
        'LOW': f"Asteroid {asteroid['name']} poses minimal threat. "
               f"At {distance:,.0f} km away, it will safely pass by Earth.",
        'MEDIUM': f"Asteroid {asteroid['name']} requires monitoring. "
                  f"With a diameter of {diameter:.0f}m and speed of {speed:.1f} km/s, "
                  f"it warrants continued observation.",
        'HIGH': f"Asteroid {asteroid['name']} is a high-risk object! "
                f"Size: {diameter:.0f}m, Speed: {speed:.1f} km/s, "
                f"Distance: {distance:,.0f} km. Close monitoring required!",
        'CRITICAL': f"⚠️ CRITICAL THREAT! Asteroid {asteroid['name']} "
                    f"({diameter:.0f}m, {speed:.1f} km/s) approaching within "
                    f"{distance:,.0f} km! Immediate attention required!"
    }
    return descriptions.get(risk_level, "Risk assessment unavailable.")

def calculate_impact_probability(asteroid):
    """
    Calculate theoretical impact probability (for educational purposes)
    NOTE: This is simplified and not for actual prediction
    """
    # Simplified formula based on miss distance
    miss_distance = asteroid['miss_distance_km']
    if miss_distance < 100000:  # Within 100,000 km
        base_prob = 0.001  # 0.1% base probability
        distance_factor = 1 - (miss_distance / 100000)
        probability = base_prob * distance_factor
    else:
        probability = 0.00001  # Very low probability
    return round(probability, 6)
