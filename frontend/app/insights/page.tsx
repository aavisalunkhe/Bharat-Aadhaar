"use client"

import * as React from "react"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Loading } from "@/components/loading"
import { ErrorMessage } from "@/components/error-message"
import { api } from "@/lib/api"
import {
    Users,
    TrendingUp,
    MapPin,
    Baby,
    BarChart3,
    Lightbulb,
    ArrowRight
} from "lucide-react"

type InsightsData = Awaited<ReturnType<typeof api.insights>>

export default function InsightsPage() {
    const [loading, setLoading] = React.useState(true)
    const [error, setError] = React.useState<string | null>(null)
    const [data, setData] = React.useState<InsightsData | null>(null)

    React.useEffect(() => {
        async function load() {
            try {
                const res = await api.insights()
                setData(res)
                setLoading(false)
            } catch {
                setError("Failed to load insights. Make sure the backend is running.")
                setLoading(false)
            }
        }
        load()
    }, [])

    if (loading) return <Loading text="Loading societal insights..." />
    if (error) return <ErrorMessage message={error} />
    if (!data) return null

    const { summary, regional, top_states, policy_insights } = data

    return (
        <div className="space-y-6">
            <div>
                <h1 className="text-2xl font-semibold">Societal Insights</h1>
                <p className="text-muted-foreground">
                    Key patterns and trends from Aadhaar enrolment and update data
                </p>
            </div>

            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
                <Card>
                    <CardHeader className="flex flex-row items-center justify-between pb-2">
                        <CardTitle className="text-sm font-medium">Total Transactions</CardTitle>
                        <BarChart3 className="h-4 w-4 text-muted-foreground" />
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold">{summary.total_transactions.toLocaleString()}</div>
                        <p className="text-xs text-muted-foreground">Across all service types</p>
                    </CardContent>
                </Card>

                <Card>
                    <CardHeader className="flex flex-row items-center justify-between pb-2">
                        <CardTitle className="text-sm font-medium">Child Enrolment Rate</CardTitle>
                        <Baby className="h-4 w-4 text-muted-foreground" />
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold">{summary.child_enrolment_pct}%</div>
                        <p className="text-xs text-muted-foreground">Of new enrolments are 0-5 years</p>
                    </CardContent>
                </Card>

                <Card>
                    <CardHeader className="flex flex-row items-center justify-between pb-2">
                        <CardTitle className="text-sm font-medium">Update:Enrolment Ratio</CardTitle>
                        <TrendingUp className="h-4 w-4 text-muted-foreground" />
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold">{summary.update_to_enrolment_ratio}</div>
                        <p className="text-xs text-muted-foreground">Updates per new enrolment</p>
                    </CardContent>
                </Card>

                <Card>
                    <CardHeader className="flex flex-row items-center justify-between pb-2">
                        <CardTitle className="text-sm font-medium">Ecosystem Status</CardTitle>
                        <Users className="h-4 w-4 text-muted-foreground" />
                    </CardHeader>
                    <CardContent>
                        <div className="flex items-center gap-2">
                            <Badge variant={summary.ecosystem_maturity === "Mature" ? "default" : "secondary"}>
                                {summary.ecosystem_maturity}
                            </Badge>
                        </div>
                        <p className="text-xs text-muted-foreground mt-1">Based on update activity</p>
                    </CardContent>
                </Card>
            </div>

            <Card>
                <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                        <MapPin className="h-5 w-5" /> Regional Distribution
                    </CardTitle>
                    <CardDescription>Activity breakdown by region</CardDescription>
                </CardHeader>
                <CardContent>
                    <div className="grid gap-4 md:grid-cols-3">
                        {Object.entries(regional.biometric).sort((a, b) => b[1] - a[1]).map(([region, value]) => (
                            <div key={region} className="border rounded-lg p-4">
                                <div className="text-lg font-semibold">{region}</div>
                                <div className="mt-2 space-y-1 text-sm">
                                    <div className="flex justify-between">
                                        <span className="text-muted-foreground">Biometric</span>
                                        <span>{value.toLocaleString()}</span>
                                    </div>
                                    <div className="flex justify-between">
                                        <span className="text-muted-foreground">Demographic</span>
                                        <span>{regional.demographic[region]?.toLocaleString() || "0"}</span>
                                    </div>
                                    <div className="flex justify-between">
                                        <span className="text-muted-foreground">Enrolment</span>
                                        <span>{regional.enrolment[region]?.toLocaleString() || "0"}</span>
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>
                </CardContent>
            </Card>

            <div className="grid gap-4 md:grid-cols-2">
                <Card>
                    <CardHeader>
                        <CardTitle>Top States by Biometric Updates</CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="space-y-2">
                            {Object.entries(top_states.by_biometric).map(([state, value], i) => (
                                <div key={state} className="flex items-center justify-between">
                                    <div className="flex items-center gap-2">
                                        <span className="text-muted-foreground w-6">{i + 1}.</span>
                                        <span>{state}</span>
                                    </div>
                                    <span className="font-medium">{value.toLocaleString()}</span>
                                </div>
                            ))}
                        </div>
                    </CardContent>
                </Card>

                <Card>
                    <CardHeader>
                        <CardTitle>Top States by New Enrolments</CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="space-y-2">
                            {Object.entries(top_states.by_enrolment).map(([state, value], i) => (
                                <div key={state} className="flex items-center justify-between">
                                    <div className="flex items-center gap-2">
                                        <span className="text-muted-foreground w-6">{i + 1}.</span>
                                        <span>{state}</span>
                                    </div>
                                    <span className="font-medium">{value.toLocaleString()}</span>
                                </div>
                            ))}
                        </div>
                    </CardContent>
                </Card>
            </div>

            <Card>
                <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                        <Lightbulb className="h-5 w-5" /> Policy Insights
                    </CardTitle>
                    <CardDescription>Actionable findings from the data analysis</CardDescription>
                </CardHeader>
                <CardContent>
                    <div className="grid gap-4 md:grid-cols-3">
                        {policy_insights.map((insight, i) => (
                            <div key={i} className="border rounded-lg p-4">
                                <h3 className="font-semibold text-lg">{insight.title}</h3>
                                <p className="text-sm text-muted-foreground mt-2">{insight.finding}</p>
                                <div className="flex items-start gap-2 mt-3 text-sm">
                                    <ArrowRight className="h-4 w-4 mt-0.5 text-primary" />
                                    <span>{insight.implication}</span>
                                </div>
                            </div>
                        ))}
                    </div>
                </CardContent>
            </Card>
        </div>
    )
}
