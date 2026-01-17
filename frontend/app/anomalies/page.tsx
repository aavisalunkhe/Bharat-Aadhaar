"use client"

import * as React from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Label } from "@/components/ui/label"
import { Input } from "@/components/ui/input"
import { Slider } from "@/components/ui/slider"
import { Badge } from "@/components/ui/badge"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Loading } from "@/components/loading"
import { ErrorMessage } from "@/components/error-message"
import { SortableTable } from "@/components/sortable-table"
import { api } from "@/lib/api"
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts"
import { Loader2 } from "lucide-react"

type Anomaly = {
  rank: number
  date: string
  district: string
  state: string
  service_type: string
  observed_value: number
  expected_value: number
  anomaly_score: number
  anomaly_type: "volume_spike" | "volume_drop" | "pattern_violation"
}

type Summary = { total_anomalies: number; by_type: Record<string, number>; by_state: Record<string, number> }

export default function AnomaliesPage() {
  const [services, setServices] = React.useState<string[]>([])
  const [loading, setLoading] = React.useState(true)
  const [error, setError] = React.useState<string | null>(null)
  const [serviceType, setServiceType] = React.useState("all")
  const [topK, setTopK] = React.useState(20)
  const [startDate, setStartDate] = React.useState("")
  const [endDate, setEndDate] = React.useState("")
  const [detecting, setDetecting] = React.useState(false)
  const [anomalies, setAnomalies] = React.useState<Anomaly[]>([])
  const [summary, setSummary] = React.useState<Summary | null>(null)

  React.useEffect(() => {
    async function load() {
      try {
        const s = await api.getServices()
        setServices(s.services)
      } catch {
        setError("Failed to load services")
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  const handleDetect = async () => {
    setDetecting(true)
    setError(null)
    try {
      const res = await api.anomalies({
        service_type: serviceType,
        top_k: topK,
        ...(startDate && { start_date: startDate }),
        ...(endDate && { end_date: endDate }),
      })
      setAnomalies(res.anomalies)
      setSummary(res.summary)
    } catch {
      setError("Failed to detect anomalies")
    } finally {
      setDetecting(false)
    }
  }

  const typeColor = (type: Anomaly["anomaly_type"]) => {
    if (type === "volume_spike") return "bg-red-100 text-red-800"
    if (type === "volume_drop") return "bg-blue-100 text-blue-800"
    return "bg-orange-100 text-orange-800"
  }

  if (loading) return <Loading text="Loading services..." />

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold">Anomaly Detection</h1>
      {error && <ErrorMessage message={error} />}
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Detection Parameters</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-4 md:grid-cols-4">
            <div className="space-y-2">
              <Label>Service Type</Label>
              <Select value={serviceType} onValueChange={setServiceType}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {services.map((s) => (
                    <SelectItem key={s} value={s}>
                      {s}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <div className="space-y-2">
              <Label>Top K: {topK}</Label>
              <Slider value={[topK]} onValueChange={([v]) => setTopK(v)} min={5} max={100} step={5} />
            </div>
            <div className="space-y-2">
              <Label>Start Date</Label>
              <Input type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} />
            </div>
            <div className="space-y-2">
              <Label>End Date</Label>
              <Input type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)} />
            </div>
          </div>
          <Button onClick={handleDetect} disabled={detecting}>
            {detecting && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
            Detect Anomalies
          </Button>
        </CardContent>
      </Card>

      {summary && (
        <div className="grid gap-4 md:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Anomalies by Type</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="h-[250px]">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={Object.entries(summary.by_type).map(([name, value]) => ({ name, value }))}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e5e5e5" />
                    <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                    <YAxis tick={{ fontSize: 12 }} />
                    <Tooltip />
                    <Bar dataKey="value" fill="#000" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Anomalies by State (Top 10)</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="h-[250px]">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={Object.entries(summary.by_state)
                      .sort((a, b) => b[1] - a[1])
                      .slice(0, 10)
                      .map(([name, value]) => ({ name, value }))}
                    layout="vertical"
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#e5e5e5" />
                    <XAxis type="number" tick={{ fontSize: 12 }} />
                    <YAxis dataKey="name" type="category" tick={{ fontSize: 11 }} width={100} />
                    <Tooltip />
                    <Bar dataKey="value" fill="#000" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {anomalies.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Detected Anomalies</CardTitle>
          </CardHeader>
          <CardContent>
            <SortableTable
              data={anomalies}
              columns={[
                { key: "rank", label: "Rank" },
                { key: "date", label: "Date" },
                { key: "district", label: "District" },
                { key: "state", label: "State" },
                { key: "service_type", label: "Service" },
                { key: "observed_value", label: "Observed", render: (v) => Math.round(Number(v)).toLocaleString() },
                { key: "expected_value", label: "Expected", render: (v) => Math.round(Number(v)).toLocaleString() },
                { key: "anomaly_score", label: "Score", render: (v) => Number(v).toFixed(2) },
                {
                  key: "anomaly_type",
                  label: "Type",
                  render: (v) => (
                    <Badge variant="secondary" className={typeColor(v as Anomaly["anomaly_type"])}>
                      {String(v).replace("_", " ")}
                    </Badge>
                  ),
                },
              ]}
            />
          </CardContent>
        </Card>
      )}
    </div>
  )
}
