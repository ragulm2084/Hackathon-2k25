import { useEffect, useState } from 'react'
import { API_BASE, authHeaders, clearAuthToken } from '../lib/api'
import LiveStream from '../components/LiveStream'
import AlertsPanel from '../components/AlertsPanel'
import StatsCharts from '../components/StatsCharts'
import { useNavigate } from 'react-router-dom'

type Video = { id: number, camera_name: string, feed_url?: string|null, status: string }

export default function DashboardPage() {
  const [videos, setVideos] = useState<Video[]>([])
  const [cameraId, setCameraId] = useState<number | undefined>(undefined)
  const [error, setError] = useState<string | null>(null)
  const [newCamName, setNewCamName] = useState('')
  const [newCamUrl, setNewCamUrl] = useState('')
  const navigate = useNavigate()

  useEffect(() => {
    async function fetchVideos(){
      try{
        const res = await fetch(`${API_BASE}/api/videos`, { headers: authHeaders() })
        if(!res.ok) throw new Error(await res.text())
        const data = await res.json()
        setVideos(data)
      }catch(e:any){ setError(e.message) }
    }
    fetchVideos()
  }, [])

  const addCamera = async () => {
    try{
      const res = await fetch(`${API_BASE}/api/upload_feed`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...authHeaders() },
        body: JSON.stringify({ camera_name: newCamName, feed_url: newCamUrl || null })
      })
      if(!res.ok) throw new Error(await res.text())
      const data = await res.json()
      setVideos(v => [...v, data])
      setNewCamName('')
      setNewCamUrl('')
    }catch(e:any){ setError(e.message) }
  }

  const logout = () => {
    clearAuthToken()
    navigate('/login')
  }

  return (
    <div className="min-h-screen p-4 space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Safety Dashboard</h1>
        <button className="bg-gray-800 text-white px-3 py-1 rounded" onClick={logout}>Logout</button>
      </div>

      <div className="grid md:grid-cols-3 gap-4">
        <div className="md:col-span-2 space-y-3">
          <div className="bg-white p-3 rounded border">
            <div className="flex items-center justify-between mb-2">
              <div className="font-semibold">Live Feed</div>
              <select className="border rounded p-1" value={cameraId ?? ''} onChange={e => setCameraId(e.target.value? Number(e.target.value): undefined)}>
                <option value="">Webcam 0</option>
                {videos.map(v => <option key={v.id} value={v.id}>{v.camera_name}</option>)}
              </select>
            </div>
            <LiveStream cameraId={cameraId} />
          </div>
          <div className="bg-white p-3 rounded border">
            <StatsCharts />
          </div>
        </div>
        <div>
          <div className="bg-white p-3 rounded border">
            <AlertsPanel />
          </div>
          <div className="bg-white p-3 rounded border mt-3 space-y-2">
            <div className="font-semibold">Add IP Camera</div>
            <input placeholder="Camera name" className="w-full border rounded p-2" value={newCamName} onChange={e=>setNewCamName(e.target.value)} />
            <input placeholder="rtsp/http url (optional)" className="w-full border rounded p-2" value={newCamUrl} onChange={e=>setNewCamUrl(e.target.value)} />
            <button className="bg-blue-600 text-white px-3 py-2 rounded" onClick={addCamera}>Add</button>
          </div>
          {error && <div className="text-red-600 text-sm mt-2">{error}</div>}
        </div>
      </div>
    </div>
  )
}
