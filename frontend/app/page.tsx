"use client";

import { AppLayout } from "@/components/app-layout";
import { MemorySourceCard } from "@/components/memory-source-card";
import { AIResponsePanel } from "@/components/ai-response-panel";
import { EmployeeCard } from "@/components/employee-card";
import { incidents, employees, runtimeMetrics } from "@/lib/sample-data";
import {
  LineChart,
  Line,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from "recharts";
import { AlertCircle, TrendingUp, Users, Clock } from "lucide-react";
import Link from "next/link";

const criticalIncidents = incidents.filter(
  (i) => i.severity === "critical"
).length;
const totalIncidents = incidents.length;
const avgResolutionTime = Math.round(
  incidents.reduce((acc, i) => acc + i.duration, 0) / incidents.length
);

export default function Dashboard() {
  const topEmployees = employees.slice(0, 3);
  const severityData = [
    { name: "Critical", value: 2, fill: "#ef4444" },
    { name: "High", value: 2, fill: "#f97316" },
    { name: "Medium", value: 1, fill: "#eab308" },
    { name: "Low", value: 1, fill: "#84cc16" },
  ];

  return (
    <AppLayout>
      {/* Hero Section with AI Query */}
      <div className="mb-8 bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-8 backdrop-blur-sm">
        <div className="max-w-2xl mb-6">
          <h1 className="text-4xl font-bold text-foreground mb-2 text-balance">
            Welcome to EchoMind
          </h1>
          <p className="text-lg text-muted-foreground text-pretty">
            AI-powered incident memory and runtime analytics for enterprises
          </p>
        </div>

        <AIResponsePanel
          title="System Intelligence"
          initialText="Good afternoon! I've analyzed your incident history. We've successfully resolved 6 incidents in the last 7 days with an average resolution time of 42 minutes. Your top performer, Elena Rodriguez, has handled 42 incidents with the fastest resolution times. The most common issue category is performance-related, accounting for 33% of incidents. Would you like me to provide deeper analysis on any specific area?"
          autoPlay={true}
        />
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <MemorySourceCard
          title="Critical Issues"
          count={criticalIncidents}
          icon="alert"
          trend={-25}
        />
        <MemorySourceCard
          title="Total Incidents"
          count={totalIncidents}
          icon="database"
          trend={12}
        />
        <MemorySourceCard
          title="Team Members"
          count={employees.length}
          icon="brain"
        />
        <MemorySourceCard
          title="Avg Resolution"
          count={avgResolutionTime}
          icon="database"
        />
      </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        {/* Runtime Metrics Chart */}
        <div className="lg:col-span-2 bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
          <h2 className="text-lg font-semibold text-foreground mb-6">
            Runtime Metrics (24h)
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
                fillOpacity={1}
                fill="url(#colorCpu)"
              />
              <Area
                type="monotone"
                dataKey="memory"
                stroke="#06b6d4"
                fillOpacity={1}
                fill="url(#colorMemory)"
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        {/* Severity Distribution */}
        <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
          <h2 className="text-lg font-semibold text-foreground mb-6">
            Severity Distribution
          </h2>
          <ResponsiveContainer width="100%" height={250}>
            <PieChart>
              <Pie
                data={severityData}
                cx="50%"
                cy="50%"
                innerRadius={60}
                outerRadius={90}
                paddingAngle={2}
                dataKey="value"
              >
                {severityData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.fill} />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{
                  backgroundColor: "#1a1a23",
                  border: "1px solid #2a2a35",
                  borderRadius: "8px",
                }}
              />
            </PieChart>
          </ResponsiveContainer>
          <div className="mt-4 space-y-2">
            {severityData.map((item) => (
              <div
                key={item.name}
                className="flex items-center justify-between text-sm"
              >
                <div className="flex items-center gap-2">
                  <div
                    className="w-3 h-3 rounded-full"
                    style={{ backgroundColor: item.fill }}
                  />
                  <span className="text-muted-foreground">{item.name}</span>
                </div>
                <span className="text-foreground font-medium">{item.value}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Recent Incidents and Top Employees */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        {/* Recent Incidents */}
        <div className="lg:col-span-2 bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-lg font-semibold text-foreground">
              Recent Incidents
            </h2>
            <Link href="/incidents">
              <span className="text-sm text-primary hover:text-primary/80">
                View All
              </span>
            </Link>
          </div>
          <div className="space-y-3">
            {incidents.slice(0, 4).map((incident) => (
              <div
                key={incident.id}
                className="border border-border rounded-lg p-4 hover:border-primary/50 transition-colors cursor-pointer group"
              >
                <div className="flex items-start justify-between mb-2">
                  <h3 className="font-medium text-foreground group-hover:text-primary transition-colors">
                    {incident.title}
                  </h3>
                  <span
                    className={`text-xs px-2 py-1 rounded font-semibold ${
                      incident.severity === "critical"
                        ? "bg-red-500/20 text-red-300"
                        : incident.severity === "high"
                        ? "bg-orange-500/20 text-orange-300"
                        : "bg-yellow-500/20 text-yellow-300"
                    }`}
                  >
                    {incident.severity.toUpperCase()}
                  </span>
                </div>
                <p className="text-sm text-muted-foreground mb-2">
                  {incident.description}
                </p>
                <div className="flex items-center justify-between text-xs text-muted-foreground">
                  <span>
                    {new Date(incident.date).toLocaleDateString()} at{" "}
                    {new Date(incident.date).toLocaleTimeString([], {
                      hour: "2-digit",
                      minute: "2-digit",
                    })}
                  </span>
                  <span>{incident.duration} min</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Top Employees */}
        <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
          <h2 className="text-lg font-semibold text-foreground mb-6">
            Top Performers
          </h2>
          <div className="space-y-4">
            {topEmployees.map((emp) => (
              <EmployeeCard
                key={emp.id}
                name={emp.name}
                role={emp.role}
                avatar={emp.avatar}
                status={emp.status}
                incidentsHandled={emp.incidentsHandled}
                avgResolutionTime={emp.avgResolutionTime}
              />
            ))}
          </div>
        </div>
      </div>
    </AppLayout>
  );
}
