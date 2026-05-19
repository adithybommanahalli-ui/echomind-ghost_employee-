"use client";

import { AppLayout } from "@/components/app-layout";
import { runtimeMetrics, incidentHistory, severityDistribution } from "@/lib/sample-data";
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  AreaChart,
  Area,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { TrendingUp, Activity, AlertTriangle, Zap } from "lucide-react";

export default function AnalyticsPage() {
  const metricsStats = {
    peakCpu: Math.max(...runtimeMetrics.map((m) => m.cpu)),
    peakMemory: Math.max(...runtimeMetrics.map((m) => m.memory)),
    avgLatency: Math.round(
      runtimeMetrics.reduce((acc, m) => acc + m.latency, 0) /
        runtimeMetrics.length
    ),
    totalErrors: Math.round(
      runtimeMetrics.reduce((acc, m) => acc + m.errorRate, 0)
    ),
  };

  return (
    <AppLayout>
      <div className="mb-8">
        <h1 className="text-4xl font-bold text-foreground mb-2">
          Runtime Analytics
        </h1>
        <p className="text-muted-foreground">
          Real-time system performance and incident metrics
        </p>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
          <div className="flex items-center gap-3 mb-4">
            <div className="p-3 bg-blue-500/20 rounded-lg">
              <Activity className="w-6 h-6 text-blue-400" />
            </div>
            <h3 className="text-sm font-medium text-muted-foreground">
              Peak CPU
            </h3>
          </div>
          <p className="text-3xl font-bold text-foreground">
            {metricsStats.peakCpu}%
          </p>
          <p className="text-xs text-muted-foreground mt-2">Last 24 hours</p>
        </div>

        <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
          <div className="flex items-center gap-3 mb-4">
            <div className="p-3 bg-cyan-500/20 rounded-lg">
              <Zap className="w-6 h-6 text-cyan-400" />
            </div>
            <h3 className="text-sm font-medium text-muted-foreground">
              Peak Memory
            </h3>
          </div>
          <p className="text-3xl font-bold text-foreground">
            {metricsStats.peakMemory}%
          </p>
          <p className="text-xs text-muted-foreground mt-2">Last 24 hours</p>
        </div>

        <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
          <div className="flex items-center gap-3 mb-4">
            <div className="p-3 bg-orange-500/20 rounded-lg">
              <TrendingUp className="w-6 h-6 text-orange-400" />
            </div>
            <h3 className="text-sm font-medium text-muted-foreground">
              Avg Latency
            </h3>
          </div>
          <p className="text-3xl font-bold text-foreground">
            {metricsStats.avgLatency}ms
          </p>
          <p className="text-xs text-muted-foreground mt-2">Last 24 hours</p>
        </div>

        <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
          <div className="flex items-center gap-3 mb-4">
            <div className="p-3 bg-red-500/20 rounded-lg">
              <AlertTriangle className="w-6 h-6 text-red-400" />
            </div>
            <h3 className="text-sm font-medium text-muted-foreground">
              Total Errors
            </h3>
          </div>
          <p className="text-3xl font-bold text-foreground">
            {metricsStats.totalErrors}
          </p>
          <p className="text-xs text-muted-foreground mt-2">Last 24 hours</p>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        {/* CPU & Memory Trends */}
        <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
          <h2 className="text-lg font-semibold text-foreground mb-6">
            System Resources
          </h2>
          <ResponsiveContainer width="100%" height={300}>
            <AreaChart data={runtimeMetrics}>
              <defs>
                <linearGradient id="colorCpu" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                </linearGradient>
                <linearGradient id="colorMemory" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#06b6d4" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#06b6d4" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#2a2a35" />
              <XAxis dataKey="time" stroke="#a0a0a8" />
              <YAxis stroke="#a0a0a8" />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#1a1a23",
                  border: "1px solid #2a2a35",
                  borderRadius: "8px",
                }}
              />
              <Legend />
              <Area
                type="monotone"
                dataKey="cpu"
                stroke="#3b82f6"
                name="CPU (%)"
                fillOpacity={1}
                fill="url(#colorCpu)"
              />
              <Area
                type="monotone"
                dataKey="memory"
                stroke="#06b6d4"
                name="Memory (%)"
                fillOpacity={1}
                fill="url(#colorMemory)"
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        {/* Latency Trend */}
        <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
          <h2 className="text-lg font-semibold text-foreground mb-6">
            Response Latency
          </h2>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={runtimeMetrics}>
              <CartesianGrid strokeDasharray="3 3" stroke="#2a2a35" />
              <XAxis dataKey="time" stroke="#a0a0a8" />
              <YAxis stroke="#a0a0a8" />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#1a1a23",
                  border: "1px solid #2a2a35",
                  borderRadius: "8px",
                }}
              />
              <Line
                type="monotone"
                dataKey="latency"
                stroke="#f97316"
                strokeWidth={2}
                dot={false}
                name="Latency (ms)"
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Incident History */}
        <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
          <h2 className="text-lg font-semibold text-foreground mb-6">
            Incident Frequency
          </h2>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={incidentHistory}>
              <CartesianGrid strokeDasharray="3 3" stroke="#2a2a35" />
              <XAxis dataKey="date" stroke="#a0a0a8" />
              <YAxis stroke="#a0a0a8" />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#1a1a23",
                  border: "1px solid #2a2a35",
                  borderRadius: "8px",
                }}
              />
              <Bar dataKey="count" fill="#3b82f6" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Error Rate Distribution */}
        <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
          <h2 className="text-lg font-semibold text-foreground mb-6">
            Error Rate Trend
          </h2>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={runtimeMetrics}>
              <CartesianGrid strokeDasharray="3 3" stroke="#2a2a35" />
              <XAxis dataKey="time" stroke="#a0a0a8" />
              <YAxis stroke="#a0a0a8" />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#1a1a23",
                  border: "1px solid #2a2a35",
                  borderRadius: "8px",
                }}
              />
              <Line
                type="monotone"
                dataKey="errorRate"
                stroke="#ef4444"
                strokeWidth={2}
                dot={false}
                name="Error Rate (%)"
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </AppLayout>
  );
}
