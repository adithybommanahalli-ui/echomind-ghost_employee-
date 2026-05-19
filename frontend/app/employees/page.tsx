"use client";

import { AppLayout } from "@/components/app-layout";
import { EmployeeCard } from "@/components/employee-card";
import { employees } from "@/lib/sample-data";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from "recharts";
import { Users, Award, TrendingUp } from "lucide-react";

export default function EmployeesPage() {
  const activeEmployees = employees.filter((e) => e.status === "active");
  const alumniEmployees = employees.filter((e) => e.status === "alumni");

  const performanceData = employees.map((emp) => ({
    name: emp.avatar,
    incidents: emp.incidentsHandled,
    avgTime: emp.avgResolutionTime,
  }));

  const totalIncidents = employees.reduce((acc, e) => acc + e.incidentsHandled, 0);
  const avgResolutionTime = Math.round(
    employees.reduce((acc, e) => acc + e.avgResolutionTime, 0) / employees.length
  );

  return (
    <AppLayout>
      <div className="mb-8">
        <h1 className="text-4xl font-bold text-foreground mb-2">Team Members</h1>
        <p className="text-muted-foreground">
          Incident response team performance and statistics
        </p>
      </div>

      {/* Key Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
        <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
          <div className="flex items-center gap-3 mb-4">
            <div className="p-3 bg-primary/20 rounded-lg">
              <Users className="w-6 h-6 text-primary" />
            </div>
            <h3 className="text-sm font-medium text-muted-foreground">
              Total Members
            </h3>
          </div>
          <p className="text-3xl font-bold text-foreground">{employees.length}</p>
          <p className="text-xs text-muted-foreground mt-2">
            {activeEmployees.length} active, {alumniEmployees.length} alumni
          </p>
        </div>

        <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
          <div className="flex items-center gap-3 mb-4">
            <div className="p-3 bg-secondary/20 rounded-lg">
              <TrendingUp className="w-6 h-6 text-secondary" />
            </div>
            <h3 className="text-sm font-medium text-muted-foreground">
              Total Incidents
            </h3>
          </div>
          <p className="text-3xl font-bold text-foreground">{totalIncidents}</p>
          <p className="text-xs text-muted-foreground mt-2">
            Handled across all members
          </p>
        </div>

        <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
          <div className="flex items-center gap-3 mb-4">
            <div className="p-3 bg-yellow-500/20 rounded-lg">
              <Award className="w-6 h-6 text-yellow-400" />
            </div>
            <h3 className="text-sm font-medium text-muted-foreground">
              Avg Resolution
            </h3>
          </div>
          <p className="text-3xl font-bold text-foreground">{avgResolutionTime}m</p>
          <p className="text-xs text-muted-foreground mt-2">
            Team average time
          </p>
        </div>
      </div>

      {/* Performance Chart */}
      <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm mb-8">
        <h2 className="text-lg font-semibold text-foreground mb-6">
          Team Performance
        </h2>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={performanceData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#2a2a35" />
            <XAxis dataKey="name" stroke="#a0a0a8" />
            <YAxis stroke="#a0a0a8" yAxisId="left" />
            <YAxis stroke="#a0a0a8" yAxisId="right" orientation="right" />
            <Tooltip
              contentStyle={{
                backgroundColor: "#1a1a23",
                border: "1px solid #2a2a35",
                borderRadius: "8px",
              }}
            />
            <Legend />
            <Bar
              yAxisId="left"
              dataKey="incidents"
              fill="#3b82f6"
              name="Incidents Handled"
              radius={[8, 8, 0, 0]}
            />
            <Bar
              yAxisId="right"
              dataKey="avgTime"
              fill="#06b6d4"
              name="Avg Resolution (min)"
              radius={[8, 8, 0, 0]}
            />
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Active Team */}
      <div className="mb-12">
        <h2 className="text-2xl font-bold text-foreground mb-6">Active Team</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {activeEmployees.map((emp) => (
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

      {/* Alumni */}
      {alumniEmployees.length > 0 && (
        <div>
          <h2 className="text-2xl font-bold text-foreground mb-6">Alumni</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {alumniEmployees.map((emp) => (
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
      )}
    </AppLayout>
  );
}
