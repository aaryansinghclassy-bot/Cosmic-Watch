
import sqlite3
from datetime import datetime
import json

def init_db():
    """Initialize database with tables"""
    conn = sqlite3.connect('database/asteroids.db')
    cursor = conn.cursor()
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS asteroids (
        id TEXT PRIMARY KEY,
        name TEXT,
        diameter_min REAL,
        diameter_max REAL,
        diameter_avg REAL,
        speed_kms REAL,
        miss_distance_km REAL,
        close_approach_date TEXT,
        orbiting_body TEXT,
        is_potentially_hazardous BOOLEAN,
        risk_score REAL,
        risk_level TEXT,
        first_observation_date TEXT,
        last_observation_date TEXT,
        data_json TEXT,
        last_updated TEXT
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS alerts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        asteroid_id TEXT,
        alert_type TEXT,
        message TEXT,
        severity TEXT,
        created_at TEXT,
        is_read BOOLEAN DEFAULT 0,
        FOREIGN KEY (asteroid_id) REFERENCES asteroids (id)
    )
    ''')
    
    conn.commit()
    conn.close()

def save_asteroid_data(asteroids):
    """Save asteroid data to database"""
    if asteroids is None:
        print("❌ No asteroid data received")
        return

    conn = sqlite3.connect('database/asteroids.db')
    cursor = conn.cursor()

    for asteroid in asteroids:
        if asteroid is None:
            print("Skipping None asteroid")
            continue
        asteroid_id = asteroid.get('id') if isinstance(asteroid, dict) else None
        if asteroid_id is None:
            print("Skipping asteroid with no ID")
            continue
        cursor.execute('''
        INSERT OR REPLACE INTO asteroids 
        (id, name, diameter_min, diameter_max, diameter_avg, speed_kms, 
         miss_distance_km, close_approach_date, orbiting_body, 
         is_potentially_hazardous, risk_score, risk_level, 
         first_observation_date, last_observation_date, data_json, last_updated)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            asteroid.get('id'),
            asteroid.get('name'),
            asteroid.get('diameter_min'),
            asteroid.get('diameter_max'),
            asteroid.get('diameter_avg'),
            asteroid.get('speed_kms'),
            asteroid.get('miss_distance_km'),
            asteroid.get('close_approach_date'),
            asteroid.get('orbiting_body'),
            asteroid.get('is_potentially_hazardous'),
            asteroid.get('risk_score'),
            asteroid.get('risk_level'),
            asteroid.get('first_observation_date'),
            asteroid.get('last_observation_date'),
            json.dumps(asteroid),
            datetime.now().isoformat()
        ))

    conn.commit()
    conn.close()

def get_all_asteroids(limit=100):
    """Get all asteroids from database"""
    conn = sqlite3.connect('database/asteroids.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('''
    SELECT * FROM asteroids 
    ORDER BY close_approach_date DESC 
    LIMIT ?
    ''', (limit,))
    
    rows = cursor.fetchall()
    asteroids = []
    
    for row in rows:
        asteroid = dict(row)
        # Parse JSON data
        if asteroid['data_json']:
            asteroid.update(json.loads(asteroid['data_json']))
        asteroids.append(asteroid)
    
    conn.close()
    return asteroids

def get_high_risk_asteroids():
    """Get asteroids with high or critical risk"""
    conn = sqlite3.connect('database/asteroids.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('''
    SELECT * FROM asteroids 
    WHERE risk_level IN ('HIGH', 'CRITICAL')
    ORDER BY close_approach_date ASC
    ''')
    
    rows = cursor.fetchall()
    alerts = [dict(row) for row in rows]
    conn.close()
    return alerts

def get_asteroid_by_id(asteroid_id):
    """Get single asteroid by ID"""
    conn = sqlite3.connect('database/asteroids.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM asteroids WHERE id = ?', (asteroid_id,))
    row = cursor.fetchone()
    
    if row:
        asteroid = dict(row)
        if asteroid['data_json']:
            asteroid.update(json.loads(asteroid['data_json']))
        conn.close()
        return asteroid
    
    conn.close()
    return None

def search_asteroids(query):
    """Search asteroids by name or ID"""
    conn = sqlite3.connect('database/asteroids.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('''
    SELECT * FROM asteroids 
    WHERE name LIKE ? OR id LIKE ?
    ORDER BY close_approach_date DESC
    ''', (f'%{query}%', f'%{query}%'))
    
    rows = cursor.fetchall()
    results = [dict(row) for row in rows]
    conn.close()
    return results
