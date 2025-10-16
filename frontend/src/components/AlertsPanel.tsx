import { useEffect, useMemo, useState } from 'react'
import { API_BASE, authHeaders, getAuthToken } from '../lib/api'

type Alert = {
  id: number
  type: string
  timestamp: string
  camera_id?: number
  confidence?: number
  image_path?: string
  severity: string
}

export default function AlertsPanel() {
  const [alerts, setAlerts] = useState<Alert[]>([])
  const [error, setError] = useState<string | null>(null)

  const token = getAuthToken()
  const wsUrl = useMemo(() => {
    if (!token) return null
    const u = new URL(API_BASE)
    u.protocol = u.protocol === 'https:' ? 'wss:' : 'ws:'
    u.pathname = '/ws/alerts'
    u.searchParams.set('token', token)
    return u.toString()
  }, [token])

  useEffect(() => {
    let socket: WebSocket | null = null
    if (wsUrl) {
      socket = new WebSocket(wsUrl)
      socket.onmessage = ev => {
        try {
          const msg = JSON.parse(ev.data)
          if (msg.event === 'alert') {
            setAlerts(prev => [msg.data as Alert, ...prev].slice(0, 50))
          }
        } catch {}
      }
    }
    return () => { socket?.close() }
  }, [wsUrl])

  useEffect(() => {
    async function fetchAlerts() {
      try {
        const res = await fetch(`${API_BASE}/api/get_alerts?page=1&page_size=20`, { headers: authHeaders() })
        if (!res.ok) throw new Error(await res.text())
        const data = await res.json()
        setAlerts(data.items)
      } catch (e: any) {
        setError(e.message)
      }
    }
    fetchAlerts()
  }, [])

  return (
    <div className="space-y-2">
      <h2 className="text-lg font-semibold">Real-time Alerts</h2>
      {error && <div className="text-red-600 text-sm">{error}</div>}
      <ul className="space-y-2 max-h-96 overflow-auto">
        {alerts.map(a => (
          <li key={a.id} className={`p-3 rounded border ${a.severity==='red'?'border-red-500 bg-red-50':a.severity==='yellow'?'border-yellow-500 bg-yellow-50':'border-green-500 bg-green-50'}`}>
            <div className="flex items-center justify-between">
              <div className="font-medium">{a.type}</div>
              <div className="text-xs text-gray-600">{new Date(a.timestamp).toLocaleString()}</div>
            </div>
            <div className="text-sm text-gray-700">Camera: {a.camera_id ?? 'Webcam'}</div>
            {a.image_path && <img src={a.image_path} alt="snapshot" className="mt-2 max-h-48 rounded" />}
          </li>
        ))}
      </ul>
    </div>
  )
}
