"use client"

import * as React from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Label } from "@/components/ui/label"
import { Input } from "@/components/ui/input"
import { Slider } from "@/components/ui/slider"
import { Checkbox } from "@/components/ui/checkbox"
import { Loading } from "@/components/loading"
import { ErrorMessage } from "@/components/error-message"
import { MultiSelect } from "@/components/multi-select"
import { SortableTable } from "@/components/sortable-table"
import { api } from "@/lib/api"
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts"
import { Loader2, DollarSign, Users, Percent } from "lucide-react"

type Allocation = {
  district: string
  date: string
  expected_demand: number
  staff_allocated: number
  daily_cost: number
  expected_coverage: number
}

type Summary = { total_cost: number; avg_coverage: number; staff_by_district: Record<string, number> }

export default function OptimizePage() {
  const [districts, setDistricts] = React.useState<string[]>([])
  const [loading, setLoading] = React.useState(true)
  const [error, setError] = React.useState<string | null>(null)
  const [selectedDistricts, setSelectedDistricts] = React.useState<string[]>([])
  const [allDistricts, setAllDistricts] = React.useState(true)
  const [horizon, setHorizon] = React.useState(7)
  const [budget, setBudget] = React.useState("")
  const [optimizing, setOptimizing] = React.useState(false)
  const [allocations, setAllocations] = React.useState<Allocation[]>([])
  const [summary, setSummary] = React.useState<Summary | null>(null)

  React.useEffect(() => {
    async function load() {
      try {
        const d = await api.getDistricts()
        setDistricts(d.districts)
      } catch {
        setError("Failed to load districts")
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  const handleOptimize = async () => {
    setOptimizing(true)
    setError(null)
    try {
      const res = await api.optimize({
        forecast_horizon: horizon,
        ...(allDistricts ? {} : { districts: selectedDistricts }),
        ...(budget && { budget: Number(budget) }),
      })
      setAllocations(res.allocations)
      setSummary(res.summary)
    } catch {
      setError("Failed to optimize allocation")
    } finally {
      setOptimizing(false)
    }
  }

  if (loading) return <Loading text="Loading districts..." />

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold">Resource Optimization</h1>
      {error && <ErrorMessage message={error} />}
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Optimization Parameters</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-4 md:grid-cols-3">
            <div className="space-y-2">
              <div className="flex items-center gap-2">
                <Checkbox id="all" checked={allDistricts} onCheckedChange={(c) => setAllDistricts(!!c)} />
                <Label htmlFor="all">All Districts</Label>
              </div>
              {!allDistricts && (
                <MultiSelect
                  options={districts}
                  values={selectedDistricts}
                  onValuesChange={setSelectedDistricts}
                  placeholder="Select districts"
                />
              )}
            </div>
            <div className="space-y-2">
              <Label>Horizon: {horizon} days</Label>
              <Slider value={[horizon]} onValueChange={([v]) => setHorizon(v)} min={7} max={90} step={1} />
            </div>
            <div className="space-y-2">
              <Label>Budget (optional)</Label>
              <Input
                type="number"
                placeholder="Enter budget"
                value={budget}
                onChange={(e) => setBudget(e.target.value)}
              />
            </div>
          </div>
          <Button onClick={handleOptimize} disabled={optimizing || (!allDistricts && selectedDistricts.length === 0)}>
            {optimizing && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
            Optimize Allocation
          </Button>
        </CardContent>
      </Card>

      {summary && (
        <>
          <div className="grid gap-4 md:grid-cols-3">
            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium">Total Cost</CardTitle>
                <DollarSign className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">₹{summary.total_cost.toLocaleString()}</div>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium">Average Coverage</CardTitle>
                <Percent className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{summary.avg_coverage.toFixed(1)}%</div>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium">Total Staff</CardTitle>
                <Users className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  {Object.values(summary.staff_by_district)
                    .reduce((a, b) => a + b, 0)
                    .toLocaleString()}
                </div>
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle className="text-base">Staff Allocation by District</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="h-[300px]">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={Object.entries(summary.staff_by_district)
                      .sort((a, b) => b[1] - a[1])
                      .slice(0, 15)
                      .map(([name, value]) => ({ name, value }))}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#e5e5e5" />
                    <XAxis dataKey="name" tick={{ fontSize: 11 }} angle={-45} textAnchor="end" height={80} />
                    <YAxis tick={{ fontSize: 12 }} />
                    <Tooltip />
                    <Bar dataKey="value" fill="#000" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>
        </>
      )}

      {allocations.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Allocation Details</CardTitle>
          </CardHeader>
          <CardContent>
            <SortableTable
              data={allocations}
              columns={[
                { key: "district", label: "District" },
                { key: "date", label: "Date" },
                { key: "expected_demand", label: "Demand", render: (v) => Math.round(Number(v)).toLocaleString() },
                { key: "staff_allocated", label: "Staff", render: (v) => Number(v).toLocaleString() },
                { key: "daily_cost", label: "Cost", render: (v) => `₹${Number(v).toLocaleString()}` },
                { key: "expected_coverage", label: "Coverage", render: (v) => `${Number(v).toFixed(1)}%` },
              ]}
            />
          </CardContent>
        </Card>
      )}
    </div>
  )
}
