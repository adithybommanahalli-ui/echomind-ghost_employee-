"use client";

import { AppLayout } from "@/components/app-layout";
import { IncidentTimeline } from "@/components/incident-timeline";
import { incidents } from "@/lib/sample-data";
import { AlertCircle, Clock, Users, TrendingUp } from "lucide-react";
import { useState } from "react";

export default function IncidentsPage() {
  const [selectedIncident, setSelectedIncident] = useState(incidents[0]);

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case "critical":
        return "text-red-400 bg-red-500/20";
      case "high":
        return "text-orange-400 bg-orange-500/20";
      case "medium":
        return "text-yellow-400 bg-yellow-500/20";
      case "low":
        return "text-green-400 bg-green-500/20";
      default:
        return "text-gray-400 bg-gray-500/20";
    }
  };

  return (
    <AppLayout>
      <div className="mb-8">
        <h1 className="text-4xl font-bold text-foreground mb-2">
          Incident Memory
        </h1>
        <p className="text-muted-foreground">
          Historical incident records with detailed timeline analysis
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Incident List */}
        <div className="lg:col-span-1">
          <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg backdrop-blur-sm overflow-hidden">
            <div className="p-6 border-b border-border">
              <h2 className="text-lg font-semibold text-foreground">
                Recent Incidents
              </h2>
            </div>
            <div className="divide-y divide-border max-h-[600px] overflow-y-auto">
              {incidents.map((incident) => (
                <div
                  key={incident.id}
                  onClick={() => setSelectedIncident(incident)}
                  className={`p-4 cursor-pointer transition-all duration-200 ${
                    selectedIncident.id === incident.id
                      ? "bg-primary/20 border-l-2 border-primary"
                      : "hover:bg-background"
                  }`}
                >
                  <div className="flex items-start justify-between mb-2">
                    <h3 className="font-medium text-foreground text-sm">
                      {incident.title}
                    </h3>
                    <span
                      className={`text-xs px-2 py-1 rounded font-semibold ${getSeverityColor(
                        incident.severity
                      )}`}
                    >
                      {incident.severity.charAt(0).toUpperCase() +
                        incident.severity.slice(1)}
                    </span>
                  </div>
                  <p className="text-xs text-muted-foreground">
                    {new Date(incident.date).toLocaleDateString()}
                  </p>
                  <div className="flex gap-3 mt-2 text-xs text-muted-foreground">
                    <span>{incident.duration}m</span>
                    <span>•</span>
                    <span>{incident.impact} affected</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Incident Details */}
        <div className="lg:col-span-2 space-y-6">
          {/* Header */}
          <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-8 backdrop-blur-sm">
            <div className="flex items-start justify-between mb-6">
              <div>
                <h2 className="text-3xl font-bold text-foreground mb-2">
                  {selectedIncident.title}
                </h2>
                <p className="text-muted-foreground">
                  {selectedIncident.description}
                </p>
              </div>
              <span
                className={`text-sm px-4 py-2 rounded-full font-bold ${getSeverityColor(
                  selectedIncident.severity
                )}`}
              >
                {selectedIncident.severity.toUpperCase()}
              </span>
            </div>

            <div className="grid grid-cols-3 gap-4">
              <div className="p-4 bg-background rounded-lg border border-border">
                <div className="flex items-center gap-2 mb-2">
                  <Clock className="w-4 h-4 text-primary" />
                  <span className="text-xs text-muted-foreground">Duration</span>
                </div>
                <p className="text-2xl font-bold text-foreground">
                  {selectedIncident.duration}m
                </p>
              </div>
              <div className="p-4 bg-background rounded-lg border border-border">
                <div className="flex items-center gap-2 mb-2">
                  <Users className="w-4 h-4 text-secondary" />
                  <span className="text-xs text-muted-foreground">Affected</span>
                </div>
                <p className="text-2xl font-bold text-foreground">
                  {selectedIncident.impact}
                </p>
              </div>
              <div className="p-4 bg-background rounded-lg border border-border">
                <div className="flex items-center gap-2 mb-2">
                  <AlertCircle className="w-4 h-4 text-red-400" />
                  <span className="text-xs text-muted-foreground">Date</span>
                </div>
                <p className="text-sm font-bold text-foreground">
                  {new Date(selectedIncident.date).toLocaleDateString()}
                </p>
              </div>
            </div>
          </div>

          {/* Timeline */}
          <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-8 backdrop-blur-sm">
            <h3 className="text-lg font-semibold text-foreground mb-6">
              Incident Timeline
            </h3>
            <IncidentTimeline events={selectedIncident.timeline} />
          </div>

          {/* Tags */}
          <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-8 backdrop-blur-sm">
            <h3 className="text-lg font-semibold text-foreground mb-4">Tags</h3>
            <div className="flex flex-wrap gap-2">
              {selectedIncident.tags.map((tag) => (
                <span
                  key={tag}
                  className="px-3 py-1 rounded-full text-xs bg-primary/20 text-primary"
                >
                  {tag}
                </span>
              ))}
            </div>
          </div>
        </div>
      </div>
    </AppLayout>
  );
}
