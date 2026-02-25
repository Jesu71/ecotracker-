from flask import Flask, render_template, request, redirect, url_for, session, jsonify

app = Flask(__name__)
app.secret_key = 'tu_clave_secreta'  # Cambiar en producción

# Base de datos temporal (para prototipo)
users = {}
trips = {}

@app.route('/')
def index():
    if 'username' in session:
        return redirect(url_for('dashboard'))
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

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html')

@app.route('/register_food')
def register_food():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('register_food.html')

@app.route('/register_trip')
def register_trip():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('trips.html')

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
    
    # Factores de emisión de comidas (kg CO₂/kg de alimento)
FOOD_EMISSION_FACTORS = {
    'pollo': 4.5,
    'res': 27.0,
    'cerdo': 6.1,
    'pescado': 5.1,
    'huevos': 4.5,
    'leche': 1.5,
    'queso': 13.5,
    'arroz': 2.7,
    'pasta': 1.3,
    'pan': 0.9,
    'frutas': 0.5,
    'verduras': 0.3,
    'hamburguesa': 2.5,  # Comida rápida
    'pizza': 2.0,        # Comida rápida
    'papas_fritas': 1.5, # Comida rápida
    'ensalada': 0.2      # Comida saludable
}

# Clasificación de alimentos
FOOD_CATEGORIES = {
    'saludable': ['pollo', 'pescado', 'huevos', 'leche', 'arroz', 'pasta', 'pan', 'frutas', 'verduras', 'ensalada'],
    'rapida': ['hamburguesa', 'pizza', 'papas_fritas'],
}

def get_food_recommendation(food_type, amount):
    emissions = amount * FOOD_EMISSION_FACTORS.get(food_type, 0)
    category = 'saludable' if food_type in FOOD_CATEGORIES['saludable'] else 'rapida'

    if category == 'saludable':
        message = f"¡Buena elección! Comer {food_type} es saludable y generó {emissions:.2f} kg de CO₂."
    else:
        message = f"Considera comer algo más saludable. Comer {food_type} generó {emissions:.2f} kg de CO₂."

    return {
        'emissions': emissions,
        'message': message,
        'category': category
    }

@app.route('/add_food', methods=['POST'])
def add_food():
    if 'username' not in session:
        return jsonify({'error': 'No has iniciado sesión'}), 401

    data = request.get_json()
    if not data:
        return jsonify({'error': 'Datos no válidos'}), 400

    food_type = data.get('type')
    amount = data.get('amount')

    if not food_type or not amount:
        return jsonify({'error': 'Faltan datos'}), 400

    try:
        amount = float(amount)
    except ValueError:
        return jsonify({'error': 'La cantidad debe ser un número'}), 400

    recommendation = get_food_recommendation(food_type, amount)

    food_record = {
        'type': food_type,
        'amount': amount,
        'date': data.get('date'),
        'emissions': recommendation['emissions'],
        'category': recommendation['category']
    }

    if 'users' not in globals():
        global users
        users = {}

    if session['username'] not in users:
        users[session['username']] = {'trips': [], 'foods': []}
    elif 'foods' not in users[session['username']]:
        users[session['username']]['foods'] = []

    users[session['username']]['foods'].append(food_record)

    return jsonify({
        'status': 'success',
        'emissions': recommendation['emissions'],
        'message': recommendation['message'],
        'category': recommendation['category']
    })
    
if __name__ == '__main__':
    app.run(debug=True)