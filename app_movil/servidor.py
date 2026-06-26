from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO
from datetime import datetime
from collections import deque

app = Flask(__name__)
app.config['SECRET_KEY'] = 'csi_lab_2026'
socketio = SocketIO(app, cors_allowed_origins="*")

historial = deque(maxlen=1000)
ultimo_estado = {
    'personas': 0,
    'confianza': 0,
    'timestamp': '',
    'csi_data': [],
    'esp32_conectado': False
}

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('actualizar_datos')
def recibir_datos(data):
    global ultimo_estado
    ultimo_estado = data
    ultimo_estado['timestamp'] = datetime.now().strftime("%H:%M:%S")
    historial.append({
        'timestamp': ultimo_estado['timestamp'],
        'personas': data['personas'],
        'confianza': data['confianza']
    })
    socketio.emit('datos_live', ultimo_estado)

@socketio.on('obtener_historial')
def enviar_historial():
    socketio.emit('historial_data', list(historial))

@socketio.on('connect')
def on_connect():
    socketio.emit('datos_live', ultimo_estado)

@app.route('/api/personas', methods=['POST'])
def api_personas():
    global ultimo_estado
    data = request.get_json()
    if not data or 'personas' not in data:
        return jsonify({'error': 'Falta campo personas'}), 400

    ultimo_estado = data
    ultimo_estado['timestamp'] = datetime.now().strftime("%H:%M:%S")
    historial.append({
        'timestamp': ultimo_estado['timestamp'],
        'personas': data['personas'],
        'confianza': data.get('confianza', 0)
    })
    socketio.emit('datos_live', ultimo_estado)
    return jsonify({'ok': True, 'personas': data['personas']})

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, debug=False)
