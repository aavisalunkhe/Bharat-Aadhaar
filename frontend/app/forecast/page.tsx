"use client"

import * as React from "react"
import { Suspense } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Label } from "@/components/ui/label"
import { Slider } from "@/components/ui/slider"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Loading } from "@/components/loading"
import { ErrorMessage } from "@/components/error-message"
import { SearchableSelect } from "@/components/searchable-select"
import { SortableTable } from "@/components/sortable-table"
import { api } from "@/lib/api"
import { Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Area, ComposedChart } from "recharts"
import { Loader2 } from "lucide-react"

type Prediction = { date: string; forecast: number; lower_bound: number; upper_bound: number }

function ForecastContent() {
  const [districts, setDistricts] = React.useState<string[]>([])
  const [services, setServices] = React.useState<string[]>([])
  const [loading, setLoading] = React.useState(true)
  const [error, setError] = React.useState<string | null>(null)
  const [district, setDistrict] = React.useState("")
  const [serviceType, setServiceType] = React.useState("")
  const [horizon, setHorizon] = React.useState(30)
  const [forecasting, setForecasting] = React.useState(false)
  const [predictions, setPredictions] = React.useState<Prediction[]>([])

  React.useEffect(() => {
    async function load() {
      try {
        const [d, s] = await Promise.all([api.getDistricts(), api.getServices()])
        setDistricts(d.districts)
        setServices(s.services)
      } catch {
        setError("Failed to load options")
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  const handleForecast = async () => {
    if (!district || !serviceType) return
    setForecasting(true)
    setError(null)
    try {
      const res = await api.forecast({ district, service_type: serviceType, horizon_days: horizon })
      setPredictions(res.forecast.predictions)
    } catch {
      setError("Failed to generate forecast")
    } finally {
      setForecasting(false)
    }
  }

  if (loading) return <Loading text="Loading options..." />

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold">Demand Forecasting</h1>
      {error && <ErrorMessage message={error} />}
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Forecast Parameters</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-4 md:grid-cols-3">
            <div className="space-y-2">
              <Label>District</Label>
              <SearchableSelect
                options={districts}
                value={district}
                onValueChange={setDistrict}
                placeholder="Select district"
                searchPlaceholder="Search districts..."
              />
            </div>
            <div className="space-y-2">
              <Label>Service Type</Label>
              <Select value={serviceType} onValueChange={setServiceType}>
                <SelectTrigger>
                  <SelectValue placeholder="Select service" />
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
              <Label>Horizon: {horizon} days</Label>
              <Slider value={[horizon]} onValueChange={([v]) => setHorizon(v)} min={7} max={90} step={1} />
            </div>
          </div>
          <Button onClick={handleForecast} disabled={forecasting || !district || !serviceType}>
            {forecasting && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
            Generate Forecast
          </Button>
        </CardContent>
      </Card>

      {predictions.length > 0 && (
        <>
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Forecast Chart</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="h-[350px]">
                <ResponsiveContainer width="100%" height="100%">
                  <ComposedChart data={predictions} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e5e5e5" />
                    <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                    <YAxis tick={{ fontSize: 12 }} />
                    <Tooltip />
                    <Area type="monotone" dataKey="upper_bound" stroke="none" fill="#e5e5e5" name="Upper Bound" />
                    <Area type="monotone" dataKey="lower_bound" stroke="none" fill="#fff" name="Lower Bound" />
                    <Line
                      type="monotone"
                      dataKey="forecast"
                      stroke="#000"
                      strokeWidth={2}
                      dot={false}
                      name="Forecast"
                    />
                  </ComposedChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Daily Predictions</CardTitle>
            </CardHeader>
            <CardContent>
              <SortableTable
                data={predictions}
                columns={[
                  { key: "date", label: "Date" },
                  { key: "forecast", label: "Forecast", render: (v) => Math.round(Number(v)).toLocaleString() },
                  { key: "lower_bound", label: "Lower Bound", render: (v) => Math.round(Number(v)).toLocaleString() },
                  { key: "upper_bound", label: "Upper Bound", render: (v) => Math.round(Number(v)).toLocaleString() },
                ]}
              />
            </CardContent>
          </Card>
        </>
      )}
    </div>
  )
}

export default function ForecastPage() {
  return (
    <Suspense fallback={<Loading text="Loading..." />}>
      <ForecastContent />
    </Suspense>
  )
}
