import requests
from datetime import datetime, timedelta
from config import Config
import time

def fetch_asteroid_data(start_date=None, end_date=None):
    """
    Fetch asteroid data from NASA NEO API
    """
    if not start_date:
        start_date = datetime.now().strftime("%Y-%m-%d")
    if not end_date:
        end_date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
    
    url = f"{Config.NASA_BASE_URL}/feed"
    params = {
        'start_date': start_date,
        'end_date': end_date,
        'api_key': Config.NASA_API_KEY
    }
    
    try:
        print(f"Fetching data from NASA API for {start_date} to {end_date}")
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        asteroids = []
        
        # Parse the response
        for date in data['near_earth_objects']:
            for asteroid in data['near_earth_objects'][date]:
                asteroid_data = parse_asteroid_data(asteroid)
                asteroids.append(asteroid_data)
        
        print(f"Successfully fetched {len(asteroids)} asteroids")
        return asteroids
    
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data from NASA API: {e}")
        return None
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None

def parse_asteroid_data(asteroid_json):
    """
    Parse raw asteroid data from NASA API
    """
    try:
        # Get close approach data (closest one)
        close_approach_data = asteroid_json['close_approach_data'][0]
        
        # Calculate average diameter
        diameter_min = asteroid_json['estimated_diameter']['kilometers']['estimated_diameter_min']
        diameter_max = asteroid_json['estimated_diameter']['kilometers']['estimated_diameter_max']
        diameter_avg = (diameter_min + diameter_max) / 2
        
        # Convert to meters for display
        diameter_avg_m = diameter_avg * 1000
        
        asteroid_data = {
            'id': asteroid_json['id'],
            'name': asteroid_json['name'],
            'nasa_jpl_url': asteroid_json['nasa_jpl_url'],
            'diameter_min': diameter_min,
            'diameter_max': diameter_max,
            'diameter_avg': diameter_avg,
            'diameter_avg_m': diameter_avg_m,
            'is_potentially_hazardous': asteroid_json['is_potentially_hazardous'],
            'close_approach_date': close_approach_data['close_approach_date'],
            'close_approach_date_full': close_approach_data['close_approach_date_full'],
            'epoch_date_close_approach': close_approach_data['epoch_date_close_approach'],
            'relative_velocity_kms': float(close_approach_data['relative_velocity']['kilometers_per_second']),
            'relative_velocity_kmh': float(close_approach_data['relative_velocity']['kilometers_per_hour']),
            'miss_distance_km': float(close_approach_data['miss_distance']['kilometers']),
            'miss_distance_lunar': float(close_approach_data['miss_distance']['lunar']),
            'orbiting_body': close_approach_data['orbiting_body'],
            'is_sentry_object': asteroid_json['is_sentry_object'],
            'absolute_magnitude_h': asteroid_json['absolute_magnitude_h'],
            'first_observation_date': asteroid_json.get('orbital_data', {}).get('first_observation_date', ''),
            'last_observation_date': asteroid_json.get('orbital_data', {}).get('last_observation_date', ''),
            'data_arc_in_days': asteroid_json.get('orbital_data', {}).get('data_arc_in_days', 0),
            'orbital_period': asteroid_json.get('orbital_data', {}).get('orbital_period', ''),
            'orbit_class_type': asteroid_json.get('orbital_data', {}).get('orbit_class', {}).get('orbit_class_type', ''),
            'orbit_class_description': asteroid_json.get('orbital_data', {}).get('orbit_class', {}).get('orbit_class_description', '')
        }
        
        return asteroid_data
    
    except Exception as e:
        print(f"Error parsing asteroid data: {e}")
        return None
