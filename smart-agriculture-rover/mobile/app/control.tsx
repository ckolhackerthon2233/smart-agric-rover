import { useState } from 'react'
import { Alert, StyleSheet, Text, TouchableOpacity, View } from 'react-native'

const commands = [
  { label: 'Forward', endpoint: 'forward' },
  { label: 'Backward', endpoint: 'back' },
  { label: 'Left', endpoint: 'left' },
  { label: 'Right', endpoint: 'right' },
  { label: 'Stop', endpoint: 'stop' },
]

export default function ControlScreen() {
  const [status, setStatus] = useState('Ready')

  async function sendCommand(endpoint: string) {
    setStatus('Sending')
    try {
      const response = await fetch(`http://10.0.0.2:8000/api/rover/${endpoint}`, { method: 'POST' })
      if (response.ok) {
        setStatus('Sent')
      } else {
        setStatus('Error')
        Alert.alert('Control Error', 'Could not send command to the rover')
      }
    } catch (error) {
      setStatus('Disconnected')
      Alert.alert('Connection Error', 'Unable to reach the backend server')
    }
    setTimeout(() => setStatus('Ready'), 1200)
  }

  return (
    <View style={styles.card}>
      <Text style={styles.title}>Manual Rover Control</Text>
      <Text style={styles.status}>Status: {status}</Text>
      <View style={styles.grid}>
        {commands.map((command) => (
          <TouchableOpacity key={command.label} style={styles.button} onPress={() => sendCommand(command.endpoint)}>
            <Text style={styles.buttonText}>{command.label}</Text>
          </TouchableOpacity>
        ))}
      </View>
    </View>
  )
}

const styles = StyleSheet.create({
  card: { backgroundColor: '#11223a', borderRadius: 20, padding: 20, marginBottom: 16 },
  title: { color: '#f8fafc', fontSize: 22, fontWeight: '700', marginBottom: 10 },
  status: { color: '#94a3b8', marginBottom: 16 },
  grid: { flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between' },
  button: { backgroundColor: '#2563eb', borderRadius: 16, paddingVertical: 16, paddingHorizontal: 18, width: '48%', marginBottom: 12 },
  buttonText: { color: '#f8fafc', fontSize: 16, fontWeight: '700', textAlign: 'center' },
})
