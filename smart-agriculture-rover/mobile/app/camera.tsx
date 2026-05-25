import { useEffect, useState } from 'react'
import { ActivityIndicator, Image, StyleSheet, Text, View } from 'react-native'

export default function CameraScreen() {
  const [imageUrl, setImageUrl] = useState('')

  useEffect(() => {
    const refresh = setInterval(() => {
      setImageUrl(`http://10.0.0.2:8000/api/camera/stream?cache=${Date.now()}`)
    }, 2000)
    return () => clearInterval(refresh)
  }, [])

  return (
    <View style={styles.card}>
      <Text style={styles.title}>Live Camera Feed</Text>
      <View style={styles.preview}>
        {!imageUrl ? (
          <ActivityIndicator color="#a3e635" />
        ) : (
          <Image source={{ uri: imageUrl }} style={styles.image} resizeMode="cover" />
        )}
      </View>
      <Text style={styles.subtitle}>Stream updated every two seconds.</Text>
    </View>
  )
}

const styles = StyleSheet.create({
  card: { backgroundColor: '#11223a', borderRadius: 20, padding: 20, marginBottom: 16 },
  title: { color: '#f8fafc', fontSize: 22, fontWeight: '700', marginBottom: 16 },
  preview: { height: 240, backgroundColor: '#0e1830', borderRadius: 16, justifyContent: 'center', overflow: 'hidden' },
  image: { width: '100%', height: '100%' },
  subtitle: { color: '#94a3b8', marginTop: 12 },
})
