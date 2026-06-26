from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO
from datetime import datetime
from collections import deque

app = Flask(__name__)
app.config['SECRET_KEY'] = 'csi_lab_2026'
socketio = SocketIO(app, cors_allowed_origins="*")

historial = deque(maxlen=1000)
modo_control = False
datos_reales = {
    'personas': 0,
    'confianza': 0,
    'timestamp': '',
    'csi_data': [],
    'esp32_conectado': False,
    'fuente': 'esp32'
}
control_data = {
    'personas': 0,
    'confianza': 0,
    'timestamp': '',
    'csi_data': [],
    'esp32_conectado': True,
    'fuente': 'control'
}

def emitir_estado():
    global modo_control
    estado = control_data if modo_control else datos_reales
    estado['modo_control'] = modo_control
    socketio.emit('datos_live', estado)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/control')
def control():
    return render_template('control.html')

@socketio.on('actualizar_datos')
def recibir_datos(data):
    global datos_reales
    datos_reales.update(data)
    datos_reales['timestamp'] = datetime.now().strftime("%H:%M:%S")
    historial.append({
        'timestamp': datos_reales['timestamp'],
        'personas': data['personas'],
        'confianza': data['confianza']
    })
    if not modo_control:
        emitir_estado()

@socketio.on('control_datos')
def recibir_control(data):
    global control_data
    control_data.update(data)
    control_data['timestamp'] = datetime.now().strftime("%H:%M:%S")
    if modo_control:
        emitir_estado()

@socketio.on('cambiar_modo')
def cambiar_modo(data):
    global modo_control
    modo_control = data.get('activo', False)
    print(f"Modo control: {'ACTIVADO' if modo_control else 'DESACTIVADO'}")
    emitir_estado()
    socketio.emit('modo_actualizado', {'activo': modo_control})

@socketio.on('obtener_historial')
def enviar_historial():
    socketio.emit('historial_data', list(historial))

@socketio.on('connect')
def on_connect():
    emitir_estado()
    socketio.emit('modo_actualizado', {'activo': modo_control})

@app.route('/api/personas', methods=['POST'])
def api_personas():
    global modo_control, control_data
    data = request.get_json()
    if not data or 'personas' not in data:
        return jsonify({'error': 'Falta campo personas'}), 400

    control_data.update(data)
    control_data['timestamp'] = datetime.now().strftime("%H:%M:%S")
    if modo_control:
        emitir_estado()
    return jsonify({'ok': True, 'personas': data['personas']})

if __name__ == '__main__':
    print("Servidor CSI iniciado en puerto 5000")
    socketio.run(app, host='0.0.0.0', port=5000, debug=False)
