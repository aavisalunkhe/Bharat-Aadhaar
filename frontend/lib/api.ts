const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:5000"

async function fetchAPI<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers: { "Content-Type": "application/json", ...options?.headers },
  })
  if (!res.ok) throw new Error("Request failed")
  return res.json()
}

export const api = {
  getHealth: () => fetchAPI<{ status: string; version: string }>("/api/health"),
  getStats: () => fetchAPI<{ status: string; districts: number; total_records: number; total_demand: number }>("/api/stats"),
  getDistricts: () => fetchAPI<{ districts: string[] }>("/api/forecast/districts"),
  getServices: () => fetchAPI<{ services: string[] }>("/api/forecast/services"),
  forecast: (data: { district: string; service_type: string; horizon_days: number }) =>
    fetchAPI<{
      status: string
      district: string
      service_type: string
      forecast: {
        predictions: { date: string; forecast: number; lower_bound: number; upper_bound: number }[]
        components: { trend: number[]; weekly: number[] }
      }
    }>("/api/forecast", { method: "POST", body: JSON.stringify(data) }),
  anomalies: (data: { service_type: string; top_k: number; start_date?: string; end_date?: string }) =>
    fetchAPI<{
      status: string
      anomalies: {
        rank: number
        date: string
        district: string
        state: string
        service_type: string
        observed_value: number
        expected_value: number
        anomaly_score: number
        anomaly_type: "volume_spike" | "volume_drop" | "pattern_violation"
      }[]
      summary: { total_anomalies: number; by_type: Record<string, number>; by_state: Record<string, number> }
    }>("/api/anomalies", { method: "POST", body: JSON.stringify(data) }),
  optimize: (data: { forecast_horizon: number; districts?: string[]; budget?: number }) =>
    fetchAPI<{
      status: string
      allocations: {
        district: string
        date: string
        expected_demand: number
        staff_allocated: number
        daily_cost: number
        expected_coverage: number
      }[]
      summary: { total_cost: number; avg_coverage: number; staff_by_district: Record<string, number> }
    }>("/api/optimize", { method: "POST", body: JSON.stringify(data) }),
  insights: () =>
    fetchAPI<{
      status: string
      summary: {
        total_biometric_updates: number
        total_demographic_updates: number
        total_new_enrolments: number
        total_transactions: number
        child_enrolment_pct: number
        update_to_enrolment_ratio: number
        ecosystem_maturity: string
      }
      regional: {
        biometric: Record<string, number>
        demographic: Record<string, number>
        enrolment: Record<string, number>
      }
      top_states: {
        by_biometric: Record<string, number>
        by_enrolment: Record<string, number>
      }
      policy_insights: { title: string; finding: string; implication: string }[]
    }>("/api/insights"),
}
