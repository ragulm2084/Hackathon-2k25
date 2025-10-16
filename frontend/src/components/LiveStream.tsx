import { API_BASE, getAuthToken } from '../lib/api'

export default function LiveStream({ cameraId }: { cameraId?: number }) {
  const token = getAuthToken()
  const src = `${API_BASE}/api/live_monitor${cameraId ? `?camera_id=${cameraId}` : ''}${token ? `${cameraId ? '&' : '?'}token=${token}` : ''}`
  return (
    <div className="w-full">
      <img src={src} className="w-full rounded border" alt="Live stream" />
    </div>
  )
}
