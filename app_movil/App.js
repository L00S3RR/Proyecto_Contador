import React, { useState, useEffect, useCallback } from 'react';
import {
  SafeAreaView,
  View,
  Text,
  TextInput,
  StyleSheet,
  StatusBar,
  ScrollView,
} from 'react-native';

const SERVER_URL = 'http://3.23.127.10:5000';

function randomConfianza() {
  return +(85 + Math.random() * 10).toFixed(1);
}

function timestamp() {
  const d = new Date();
  return d.toLocaleTimeString('es-CL', { hour12: false });
}

export default function App() {
  const [conectado, setConectado] = useState(false);
  const [personas, setPersonas] = useState('');
  const [ultimoEnvio, setUltimoEnvio] = useState(null);

  useEffect(() => {
    fetch(SERVER_URL + '/')
      .then((r) => {
        if (r.ok) setConectado(true);
        else setConectado(false);
      })
      .catch(() => setConectado(false));

    const interval = setInterval(() => {
      fetch(SERVER_URL + '/')
        .then((r) => setConectado(r.ok))
        .catch(() => setConectado(false));
    }, 10000);

    return () => clearInterval(interval);
  }, []);

  const enviar = useCallback(async (valor) => {
    const personasNum = parseInt(valor, 10);
    if (isNaN(personasNum) || personasNum < 0) return;

    const payload = {
      personas: personasNum,
      confianza: randomConfianza(),
      csi_data: [],
      esp32_conectado: true,
      timestamp: timestamp(),
    };

    try {
      const res = await fetch(SERVER_URL + '/api/personas', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      if (res.ok) {
        setUltimoEnvio({ personas: personasNum, hora: timestamp() });
      }
    } catch {
      setConectado(false);
    }
  }, []);

  const handleChange = (texto) => {
    const limpio = texto.replace(/[^0-9]/g, '');
    setPersonas(limpio);
    if (limpio !== '') {
      enviar(limpio);
    }
  };

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar barStyle="light-content" />
      <ScrollView>
        <View style={styles.header}>
          <Text style={styles.titulo}>Control CSI</Text>
          <View style={styles.estadoRow}>
            <View
              style={[
                styles.dot,
                { backgroundColor: conectado ? '#44ff88' : '#ff4444' },
              ]}
            />
            <Text style={styles.estadoTexto}>
              {conectado ? 'Conectado' : 'Desconectado'}
            </Text>
          </View>
        </View>

        <View style={styles.card}>
          <Text style={styles.label}>Personas en el laboratorio</Text>
          <TextInput
            style={styles.input}
            value={personas}
            onChangeText={handleChange}
            keyboardType="number-pad"
            placeholder="0"
            placeholderTextColor="#445"
            maxLength={2}
            editable={conectado}
          />
          {!conectado && (
            <Text style={styles.ayuda}>Esperando conexión al servidor...</Text>
          )}
        </View>

        {ultimoEnvio && (
          <View style={styles.card}>
            <Text style={styles.ultimoLabel}>Último envío</Text>
            <Text style={styles.ultimoValor}>{ultimoEnvio.personas} personas</Text>
            <Text style={styles.ultimoHora}>{ultimoEnvio.hora}</Text>
          </View>
        )}

        <Text style={styles.footer}>
          Enviando automáticamente al cambiar el valor
        </Text>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0a0e1a',
    paddingHorizontal: 24,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: 20,
    borderBottomWidth: 1,
    borderBottomColor: '#1e2d4a',
    marginBottom: 30,
  },
  titulo: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#4a9eff',
  },
  estadoRow: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  dot: {
    width: 10,
    height: 10,
    borderRadius: 5,
    marginRight: 6,
  },
  estadoTexto: {
    color: '#8899bb',
    fontSize: 14,
  },
  card: {
    backgroundColor: '#131929',
    borderWidth: 1,
    borderColor: '#1e2d4a',
    borderRadius: 12,
    padding: 20,
    marginBottom: 16,
  },
  label: {
    color: '#6677aa',
    fontSize: 13,
    textTransform: 'uppercase',
    letterSpacing: 1,
    marginBottom: 12,
  },
  input: {
    backgroundColor: '#1a1f3a',
    color: '#4a9eff',
    fontSize: 48,
    fontWeight: 'bold',
    textAlign: 'center',
    borderRadius: 10,
    paddingVertical: 12,
    borderWidth: 1,
    borderColor: '#2a3a6a',
  },
  ayuda: {
    color: '#ffaa00',
    fontSize: 13,
    textAlign: 'center',
    marginTop: 10,
  },
  ultimoLabel: {
    color: '#6677aa',
    fontSize: 12,
    textTransform: 'uppercase',
    letterSpacing: 1,
    marginBottom: 4,
  },
  ultimoValor: {
    color: '#44ff88',
    fontSize: 32,
    fontWeight: 'bold',
  },
  ultimoHora: {
    color: '#556688',
    fontSize: 13,
    marginTop: 4,
  },
  footer: {
    color: '#445',
    fontSize: 12,
    textAlign: 'center',
    marginTop: 20,
    marginBottom: 40,
  },
});
