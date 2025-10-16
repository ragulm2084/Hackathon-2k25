import { useEffect, useState } from 'react'
import { API_BASE, authHeaders } from '../lib/api'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'

type Row = { date: string, total_detections: number, ppe_violations: number, unsafe_actions: number }

export default function StatsCharts() {
  const [rows, setRows] = useState<Row[]>([])
  const [error, setError] = useState<string | null>(null)
  useEffect(() => {
    async function run(){
      try{
        const res = await fetch(`${API_BASE}/api/get_statistics?days=14`, { headers: authHeaders() })
        if(!res.ok) throw new Error(await res.text())
        const data = await res.json()
        setRows(data)
      }catch(e:any){ setError(e.message) }
    }
    run()
  }, [])

  return (
    <div className="space-y-2">
      <h2 className="text-lg font-semibold">Analytics</h2>
      {error && <div className="text-red-600 text-sm">{error}</div>}
      <div className="h-64 bg-white rounded p-2 border">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={rows}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="total_detections" stroke="#3b82f6" />
            <Line type="monotone" dataKey="ppe_violations" stroke="#ef4444" />
            <Line type="monotone" dataKey="unsafe_actions" stroke="#f59e0b" />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}
