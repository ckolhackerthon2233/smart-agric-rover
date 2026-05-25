import { useState } from 'react'
import { SafeAreaView, ScrollView, StatusBar, StyleSheet, Text, TouchableOpacity, View } from 'react-native'
import DashboardScreen from './app/dashboard'
import CameraScreen from './app/camera'
import ControlScreen from './app/control'

const tabs = [
  { key: 'dashboard', label: 'Dashboard' },
  { key: 'camera', label: 'Camera' },
  { key: 'control', label: 'Control' },
]

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard')

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar barStyle="light-content" backgroundColor="#02111e" />
      <View style={styles.tabBar}>
        {tabs.map((tab) => (
          <TouchableOpacity key={tab.key} style={styles.tabButton} onPress={() => setActiveTab(tab.key)}>
            <Text style={[styles.tabLabel, activeTab === tab.key && styles.tabLabelActive]}>{tab.label}</Text>
          </TouchableOpacity>
        ))}
      </View>
      <ScrollView contentContainerStyle={styles.content}>
        {activeTab === 'dashboard' && <DashboardScreen />}
        {activeTab === 'camera' && <CameraScreen />}
        {activeTab === 'control' && <ControlScreen />}
      </ScrollView>
    </SafeAreaView>
  )
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#02111e' },
  tabBar: { flexDirection: 'row', justifyContent: 'space-around', paddingVertical: 12, backgroundColor: '#0d1d2f' },
  tabButton: { paddingVertical: 8, paddingHorizontal: 14 },
  tabLabel: { color: '#94a3b8', fontSize: 16 },
  tabLabelActive: { color: '#a3e635', fontWeight: '700' },
  content: { padding: 16 },
})
