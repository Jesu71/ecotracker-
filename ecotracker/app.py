from flask import Flask, render_template, request, redirect, url_for, session, jsonify

app = Flask(__name__)
app.secret_key = 'tu_clave_secreta'  # Cambiar en producción

# Base de datos temporal (para prototipo)
users = {}
trips = {}

@app.route('/')
def index():
    if 'username' in session:
        return render_template('trips.html', username=session['username'])
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username in users:
            return "Usuario ya existe", 400
        users[username] = {'password': password, 'trips': []}
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username in users and users[username]['password'] == password:
            session['username'] = username
            return redirect(url_for('index'))
        return "Credenciales incorrectas", 401
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('index'))

# Factores de emisión (kg CO₂/km)
EMISSION_FACTORS = {
    'car': 0.25,
    'bus': 0.10,
    'bike': 0.00
}

def get_bike_time(distance):
    # Velocidad promedio en bicicleta: 15 km/h
    speed = 15
    time_hours = distance / speed
    if time_hours < 1:
        return f"{int(time_hours * 60)} minutos"
    else:
        return f"{time_hours:.1f} horas"

def get_recommendation(trip_type, distance):
    bike_time = get_bike_time(distance)
    recommendations = {
        'car': {
            'message': f"¿Sabías que podrías ir en bicicleta? Tomaría aproximadamente {bike_time} y no emitirías CO₂.",
            'feasible': distance <= 10  # Asumimos que distancias <= 10 km son factibles en bicicleta
        },
        'bus': {
            'message': f"¿Sabías que podrías ir en bicicleta? Tomaría aproximadamente {bike_time} y no emitirías CO₂.",
            'feasible': distance <= 10
        },
        'bike': {
            'message': "¡Excelente elección! La bicicleta no emite CO₂.",
            'feasible': True
        }
    }
    return recommendations.get(trip_type, {'message': 'No hay sugerencias disponibles.', 'feasible': False})

@app.route('/add_trip', methods=['POST'])
def add_trip():
    if 'username' not in session:
        return jsonify({'error': 'No has iniciado sesión'}), 401

    data = request.get_json()
    if not data:
        return jsonify({'error': 'Datos no válidos'}), 400

    trip_type = data.get('type')
    distance = data.get('distance')

    if not trip_type or not distance:
        return jsonify({'error': 'Faltan datos'}), 400

    try:
        distance = float(distance)
    except ValueError:
        return jsonify({'error': 'La distancia debe ser un número'}), 400

    # Calcular emisiones
    emissions = distance * EMISSION_FACTORS.get(trip_type, 0)

    # Obtener recomendación
    recommendation = get_recommendation(trip_type, distance)

    # Guardar el viaje con emisiones y recomendación
    trip = {
        'type': trip_type,
        'distance': distance,
        'date': data.get('date'),
        'emissions': emissions,
        'recommendation': recommendation
    }

    if 'users' not in globals():
        global users
        users = {}

    if session['username'] not in users:
        users[session['username']] = {'trips': []}

    users[session['username']]['trips'].append(trip)

    return jsonify({
        'status': 'success',
        'emissions': emissions,
        'vehicle_type': {'car': 'Coche', 'bus': 'Bus', 'bike': 'Bicicleta'}.get(trip_type, 'Desconocido'),
        'recommendation': recommendation
    })
if __name__ == '__main__':
    app.run(debug=True)