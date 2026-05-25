import { useEffect, useState } from 'react'
import { ActivityIndicator, StyleSheet, Text, View } from 'react-native'

export default function DashboardScreen() {
  const [latest, setLatest] = useState<any>(null)

  useEffect(() => {
    fetchLatest()
    const timer = setInterval(fetchLatest, 5000)
    return () => clearInterval(timer)
  }, [])

  async function fetchLatest() {
    try {
      const response = await fetch('http://10.0.0.2:8000/api/latest')
      if (!response.ok) return
      setLatest(await response.json())
    } catch (error) {
      console.warn('Dashboard fetch failed', error)
    }
  }

  return (
    <View style={styles.card}>
      <Text style={styles.title}>Field Monitor</Text>
      {!latest ? (
        <ActivityIndicator color="#a3e635" />
      ) : (
        <View style={styles.row}>
          <View style={styles.metric}>
            <Text style={styles.metricLabel}>Distance</Text>
            <Text style={styles.metricValue}>{latest.distance.toFixed(1)} cm</Text>
          </View>
          <View style={styles.metric}>
            <Text style={styles.metricLabel}>Soil</Text>
            <Text style={styles.metricValue}>{latest.soil_moisture}</Text>
          </View>
          <View style={styles.metric}>
            <Text style={styles.metricLabel}>Obstacle</Text>
            <Text style={styles.metricValue}>{latest.obstacle_status}</Text>
          </View>
        </View>
      )}
    </View>
  )
}

const styles = StyleSheet.create({
  card: { backgroundColor: '#11223a', borderRadius: 20, padding: 20, marginBottom: 16 },
  title: { color: '#f8fafc', fontSize: 22, fontWeight: '700', marginBottom: 16 },
  row: { flexDirection: 'column' },
  metric: { backgroundColor: '#0e1830', borderRadius: 16, padding: 14, marginBottom: 12 },
  metricLabel: { color: '#94a3b8', marginBottom: 8 },
  metricValue: { color: '#e2e8f0', fontSize: 18, fontWeight: '700' },
})
