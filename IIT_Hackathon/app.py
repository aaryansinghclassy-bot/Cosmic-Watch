from flask import Flask, render_template, jsonify, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, render_template, jsonify, request, redirect, url_for
from modules.data_fetcher import fetch_asteroid_data
from modules.risk_analyzer import calculate_risk_score, categorize_risk
from modules.visualizer import create_risk_chart, create_timeline_chart
from database import init_db, save_asteroid_data, get_all_asteroids, get_high_risk_asteroids
from pyngrok import ngrok


app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change to a secure random value

# --- SUGGEST ENDPOINT (moved here after app is defined) ---
from modules.groq_suggest import query_groq_model
@app.route('/suggest', methods=['POST'])
def suggest():
    data = request.get_json()
    user_query = data.get('query')
    if not user_query:
        return jsonify({'error': 'No query provided'}), 400

    # Fetch latest asteroid data (you can adjust date range as needed)
    today = datetime.now().strftime("%Y-%m-%d")
    next_week = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
    asteroids = fetch_asteroid_data(today, next_week)

    # Only send a summary or top N asteroids to Groq to avoid token limits
    asteroid_summary = [
        {
            'name': a.get('name'),
            'risk_level': a.get('risk_level'),
            'close_approach_date': a.get('close_approach_date'),
            'miss_distance_km': a.get('miss_distance_km'),
            'diameter_avg_m': a.get('diameter_avg_m'),
            'relative_velocity_kms': a.get('relative_velocity_kms')
        }
        for a in asteroids[:20]
    ]

    try:
        suggestion = query_groq_model(user_query, asteroid_summary)
        return jsonify({'suggestion': suggestion})
    except Exception as e:
        import traceback
        tb = traceback.format_exc()
        print('Error in /suggest:', tb)
        return jsonify({'error': str(e), 'traceback': tb}), 500
from flask import Flask, render_template, jsonify, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, render_template, jsonify, request, redirect, url_for
from modules.data_fetcher import fetch_asteroid_data
from modules.risk_analyzer import calculate_risk_score, categorize_risk
from modules.visualizer import create_risk_chart, create_timeline_chart
from database import init_db, save_asteroid_data, get_all_asteroids, get_high_risk_asteroids


app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change to a secure random value

# Custom 404 handler to show Not Found message in footer
@app.errorhandler(404)
def page_not_found(e):
    return render_template("about.html", not_found=True), 404

# Minimal test route for debug
@app.route("/test")
def test():
    return "TEST PAGE WORKING"

# ...existing code...

@app.route("/about")
def about():
    return render_template("about.html")
import json
from datetime import datetime, timedelta
import threading
## chatbot_bp import removed
import schedule
import time

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change to a secure random value
# Routes
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        # Dummy user check (replace with DB lookup)
        user = session.get('users', {}).get(email)
        if user and check_password_hash(user['password'], password):
            session['user'] = {'name': user['name'], 'email': email}
            return redirect(url_for('dashboard'))
        return render_template('login.html', loginMsg='Invalid credentials')
    return render_template('login.html')

@app.route('/signup', methods=['POST'])
def signup():
    name = request.form['name']
    email = request.form['email']
    password = request.form['password']
    users = session.get('users', {})
    if email in users:
        return render_template('login.html', signupMsg='Email already exists')
    users[email] = {'name': name, 'password': generate_password_hash(password)}
    session['users'] = users
    return render_template('login.html', signupMsg='Account created! Please login.')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

# Initialize database
init_db()

def background_data_fetch():
    """Background task to fetch data daily"""
    print("Fetching asteroid data from NASA...")
    today = datetime.now().strftime("%Y-%m-%d")
    next_week = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")

    data = fetch_asteroid_data(today, next_week)
    print("Fetched Data:", data)
    print("Type of data:", type(data))
    if data:
        save_asteroid_data(data)
        print("Data updated successfully!")
    else:
        print("Failed to fetch data")

def run_scheduler():
    """Run scheduled tasks"""
    schedule.every().day.at("08:00").do(background_data_fetch)
    
    while True:
        schedule.run_pending()
        time.sleep(3600)  # Check every hour

# Start background scheduler in separate thread
scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
scheduler_thread.start()

## Chatbot blueprint registration removed

# Routes
@app.route('/')
def index():
    """Home page"""
    if 'user' not in session:
        return redirect(url_for('login'))
    return redirect(url_for('dashboard'))

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    date_filter = request.args.get('date')
    asteroids = get_all_asteroids(limit=200)
    if date_filter:
        asteroids = [a for a in asteroids if a.get('close_approach_date') == date_filter]
    stats = {
        'total': len(asteroids),
        'critical': len([a for a in asteroids if a['risk_level'] == 'CRITICAL']),
        'high': len([a for a in asteroids if a['risk_level'] == 'HIGH']),
        'medium': len([a for a in asteroids if a['risk_level'] == 'MEDIUM']),
        'low': len([a for a in asteroids if a['risk_level'] == 'LOW'])
    }
    return render_template('dashboard.html', asteroids=asteroids, stats=stats, user=session['user'])

@app.route('/fetch-data')
def fetch_data():
    """Manual data fetch endpoint"""
    try:
        today = datetime.now().strftime("%Y-%m-%d")
        next_week = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
        
        data = fetch_asteroid_data(today, next_week)
        if data:
            save_asteroid_data(data)
            return jsonify({"success": True, "message": f"Fetched {len(data)} asteroids"})
        return jsonify({"success": False, "message": "No data received"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})

@app.route('/asteroid/<id>')
def asteroid_detail(id):
    """Single asteroid details"""
    from database import get_asteroid_by_id
    asteroid = get_asteroid_by_id(id)
    if asteroid:
        return render_template('asteroid_detail.html', asteroid=asteroid)
    return redirect(url_for('dashboard'))

@app.route('/api/asteroids')
def api_asteroids():
    """API endpoint for asteroids data"""
    asteroids = get_all_asteroids()
    return jsonify(asteroids)

@app.route('/api/risk-chart')
def api_risk_chart():
    """API endpoint for risk chart data"""
    asteroids = get_all_asteroids()
    chart_data = create_risk_chart(asteroids)
    return jsonify(chart_data)

@app.route('/api/alerts')
def api_alerts():
    """Get high risk alerts"""
    alerts = get_high_risk_asteroids()
    print("/api/alerts called, alerts:", alerts)
    return jsonify(alerts)

@app.route('/search', methods=['GET', 'POST'])
def search():
    """Search asteroids"""
    if request.method == 'POST':
        query = request.form.get('query', '')
    else:
        query = request.args.get('q', '')
    from database import search_asteroids
    results = search_asteroids(query)
    stats = {
        'total': len(results),
        'critical': len([a for a in results if a.get('risk_level') == 'CRITICAL']),
        'high': len([a for a in results if a.get('risk_level') == 'HIGH']),
        'medium': len([a for a in results if a.get('risk_level') == 'MEDIUM']),
        'low': len([a for a in results if a.get('risk_level') == 'LOW'])
    }
    return render_template('dashboard.html', asteroids=results, stats=stats)

if __name__ == '__main__':
    import os
    # Initial data fetch
    background_data_fetch()
    print(app.url_map)
    
    # Get port from environment variable or use 5000
    port = int(os.environ.get('PORT', 5000))
    
    # Setup ngrok tunnel for global access (development only)
    if os.environ.get('ENVIRONMENT') == 'development':
        try:
            public_url = ngrok.connect(port)
            print(f'\n\n🌍 LIVE GLOBAL URL: {public_url}\n')
            print('Your application is now live globally!')
            print(f'Share this link: {public_url}\n\n')
        except Exception as e:
            print(f'Note: ngrok tunnel setup. Running on localhost only.')
            print(f'To access globally, ensure you have ngrok authtoken set: ngrok config add-authtoken <token>')
    
    app.run(debug=False, host='0.0.0.0', port=port)
