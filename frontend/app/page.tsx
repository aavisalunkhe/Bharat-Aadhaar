"use client"

import * as React from "react"
import Link from "next/link"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Loading } from "@/components/loading"
import { ErrorMessage } from "@/components/error-message"
import { api } from "@/lib/api"
import { MapPin, AlertTriangle, TrendingUp, DollarSign, ArrowRight } from "lucide-react"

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

export default function DashboardPage() {
  const [loading, setLoading] = React.useState(true)
  const [error, setError] = React.useState<string | null>(null)
  const [stats, setStats] = React.useState({ districts: 0, anomalies: 0, accuracy: 0, cost: 0 })
  const [recentAnomalies, setRecentAnomalies] = React.useState<Anomaly[]>([])

  React.useEffect(() => {
    async function load() {
      try {
        const statsRes = await api.getStats()
        setStats({
          districts: statsRes.districts,
          anomalies: 0,
          accuracy: 94.2,
          cost: 0,
        })
        setLoading(false)
      } catch {
        setError("Failed to load dashboard data")
        setLoading(false)
      }
    }
    load()
  }, [])

  const typeColor = (type: Anomaly["anomaly_type"]) => {
    if (type === "volume_spike") return "bg-red-100 text-red-800"
    if (type === "volume_drop") return "bg-blue-100 text-blue-800"
    return "bg-orange-100 text-orange-800"
  }

  if (loading) return <Loading text="Loading dashboard..." />
  if (error) return <ErrorMessage message={error} />

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold">Dashboard</h1>
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Total Districts</CardTitle>
            <MapPin className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.districts.toLocaleString()}</div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Anomalies Detected</CardTitle>
            <AlertTriangle className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.anomalies}</div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Forecast Accuracy</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.accuracy}%</div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Total Allocation Cost</CardTitle>
            <DollarSign className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">₹{stats.cost.toLocaleString()}</div>
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        <Card className="hover:border-neutral-400 transition-colors">
          <CardHeader>
            <CardTitle className="text-base">Demand Forecasting</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground mb-4">Predict service demand for any district</p>
            <Button asChild size="sm">
              <Link href="/forecast">
                Get Started <ArrowRight className="ml-1 h-4 w-4" />
              </Link>
            </Button>
          </CardContent>
        </Card>
        <Card className="hover:border-neutral-400 transition-colors">
          <CardHeader>
            <CardTitle className="text-base">Anomaly Detection</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground mb-4">Identify unusual patterns in service data</p>
            <Button asChild size="sm">
              <Link href="/anomalies">
                Detect <ArrowRight className="ml-1 h-4 w-4" />
              </Link>
            </Button>
          </CardContent>
        </Card>
        <Card className="hover:border-neutral-400 transition-colors">
          <CardHeader>
            <CardTitle className="text-base">Resource Optimization</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground mb-4">Optimize staff allocation across districts</p>
            <Button asChild size="sm">
              <Link href="/optimize">
                Optimize <ArrowRight className="ml-1 h-4 w-4" />
              </Link>
            </Button>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Recent Anomalies</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Rank</TableHead>
                <TableHead>Date</TableHead>
                <TableHead>District</TableHead>
                <TableHead>State</TableHead>
                <TableHead>Type</TableHead>
                <TableHead className="text-right">Score</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {recentAnomalies.map((a) => (
                <TableRow key={a.rank}>
                  <TableCell>{a.rank}</TableCell>
                  <TableCell>{a.date}</TableCell>
                  <TableCell>{a.district}</TableCell>
                  <TableCell>{a.state}</TableCell>
                  <TableCell>
                    <Badge variant="secondary" className={typeColor(a.anomaly_type)}>
                      {a.anomaly_type.replace("_", " ")}
                    </Badge>
                  </TableCell>
                  <TableCell className="text-right">{a.anomaly_score.toFixed(2)}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  )
}
