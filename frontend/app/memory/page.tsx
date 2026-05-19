"use client";

import { AppLayout } from "@/components/app-layout";
import { incidents, employees } from "@/lib/sample-data";
import { Brain, Link2, Database } from "lucide-react";
import { useState } from "react";

export default function MemoryPage() {
  const [hoveredNode, setHoveredNode] = useState<string | null>(null);

  // Create a simplified graph representation
  const graphWidth = 900;
  const graphHeight = 600;

  // Incident nodes arranged in a circle
  const incidentNodes = incidents.map((incident, index) => {
    const angle = (index / incidents.length) * Math.PI * 2;
    const radius = 150;
    return {
      id: `incident-${incident.id}`,
      x: graphWidth / 2 + radius * Math.cos(angle),
      y: graphHeight / 2 + radius * Math.sin(angle),
      label: incident.title,
      type: "incident",
      severity: incident.severity,
      data: incident,
    };
  });

  // Employee nodes arranged around the center
  const employeeNodes = employees.slice(0, 3).map((emp, index) => {
    const angle = (index / 3) * Math.PI * 2 + Math.PI;
    const radius = 100;
    return {
      id: `employee-${emp.id}`,
      x: graphWidth / 2 + radius * Math.cos(angle),
      y: graphHeight / 2 + radius * Math.sin(angle),
      label: emp.name,
      type: "employee",
      data: emp,
    };
  });

  const allNodes = [
    {
      id: "center",
      x: graphWidth / 2,
      y: graphHeight / 2,
      label: "EchoMind",
      type: "center",
    },
    ...incidentNodes,
    ...employeeNodes,
  ];

  return (
    <AppLayout>
      <div className="mb-8">
        <h1 className="text-4xl font-bold text-foreground mb-2">
          Memory Visualization
        </h1>
        <p className="text-muted-foreground">
          Network graph showing relationships between incidents and team members
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6 mb-8">
        {/* Legend */}
        <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
          <h3 className="text-lg font-semibold text-foreground mb-6">Legend</h3>
          <div className="space-y-4">
            <div className="flex items-center gap-3">
              <div className="w-4 h-4 rounded-full bg-cyan-400" />
              <span className="text-sm text-muted-foreground">Center Hub</span>
            </div>
            <div className="flex items-center gap-3">
              <div className="w-4 h-4 rounded-full bg-red-400" />
              <span className="text-sm text-muted-foreground">
                Critical Incident
              </span>
            </div>
            <div className="flex items-center gap-3">
              <div className="w-4 h-4 rounded-full bg-orange-400" />
              <span className="text-sm text-muted-foreground">High Incident</span>
            </div>
            <div className="flex items-center gap-3">
              <div className="w-4 h-4 rounded-full bg-yellow-400" />
              <span className="text-sm text-muted-foreground">
                Medium Incident
              </span>
            </div>
            <div className="flex items-center gap-3">
              <div className="w-4 h-4 rounded-full bg-blue-400" />
              <span className="text-sm text-muted-foreground">Team Member</span>
            </div>
          </div>

          <div className="mt-8 pt-8 border-t border-border">
            <h4 className="font-semibold text-foreground mb-4">Statistics</h4>
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-muted-foreground">Total Incidents</span>
                <span className="text-foreground font-medium">
                  {incidents.length}
                </span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-muted-foreground">Team Members</span>
                <span className="text-foreground font-medium">
                  {employees.length}
                </span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-muted-foreground">Connections</span>
                <span className="text-foreground font-medium">
                  {incidents.length + employees.length}
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Graph */}
        <div className="lg:col-span-3">
          <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm overflow-auto">
            <svg width="100%" height="600" className="border border-border rounded-lg">
              <defs>
                <marker
                  id="arrowhead"
                  markerWidth="10"
                  markerHeight="10"
                  refX="9"
                  refY="3"
                  orient="auto"
                >
                  <polygon points="0 0, 10 3, 0 6" fill="#6b7280" />
                </marker>
              </defs>

              {/* Draw connections from center to all nodes */}
              {allNodes
                .filter((n) => n.type !== "center")
                .map((node) => (
                  <line
                    key={`line-${node.id}`}
                    x1={graphWidth / 2}
                    y1={graphHeight / 2}
                    x2={node.x}
                    y2={node.y}
                    stroke="#404050"
                    strokeWidth="1"
                    markerEnd="url(#arrowhead)"
                  />
                ))}

              {/* Draw nodes */}
              {allNodes.map((node) => {
                let nodeColor = "#3b82f6";
                let nodeSize = 8;

                if (node.type === "center") {
                  nodeColor = "#06b6d4";
                  nodeSize = 16;
                } else if (node.type === "incident") {
                  if (node.severity === "critical") nodeColor = "#ef4444";
                  else if (node.severity === "high") nodeColor = "#f97316";
                  else if (node.severity === "medium") nodeColor = "#eab308";
                  else nodeColor = "#84cc16";
                  nodeSize = 10;
                } else if (node.type === "employee") {
                  nodeColor = "#3b82f6";
                  nodeSize = 10;
                }

                return (
                  <g
                    key={node.id}
                    onMouseEnter={() => setHoveredNode(node.id)}
                    onMouseLeave={() => setHoveredNode(null)}
                    style={{ cursor: "pointer" }}
                  >
                    <circle
                      cx={node.x}
                      cy={node.y}
                      r={nodeSize}
                      fill={nodeColor}
                      opacity={
                        hoveredNode === null || hoveredNode === node.id ? 1 : 0.3
                      }
                      className="transition-opacity duration-200"
                    />
                    {hoveredNode === node.id && (
                      <>
                        <circle
                          cx={node.x}
                          cy={node.y}
                          r={nodeSize + 6}
                          fill="none"
                          stroke={nodeColor}
                          strokeWidth="1"
                          opacity="0.5"
                        />
                        <text
                          x={node.x}
                          y={node.y - nodeSize - 16}
                          textAnchor="middle"
                          fill="#f5f5f7"
                          fontSize="12"
                          fontWeight="bold"
                          className="pointer-events-none select-none"
                        >
                          {node.label}
                        </text>
                      </>
                    )}
                  </g>
                );
              })}
            </svg>
          </div>
        </div>
      </div>

      {/* Details Section */}
      <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
        <h3 className="text-lg font-semibold text-foreground mb-4">
          Memory Network Details
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="p-4 bg-background rounded-lg border border-border">
            <div className="flex items-center gap-3 mb-3">
              <Brain className="w-5 h-5 text-secondary" />
              <span className="font-semibold text-foreground">Incidents</span>
            </div>
            <p className="text-sm text-muted-foreground">
              {incidents.length} incident nodes connected to the memory hub. Click
              any node to explore connections.
            </p>
          </div>
          <div className="p-4 bg-background rounded-lg border border-border">
            <div className="flex items-center gap-3 mb-3">
              <Database className="w-5 h-5 text-primary" />
              <span className="font-semibold text-foreground">Team Members</span>
            </div>
            <p className="text-sm text-muted-foreground">
              {employees.length} team members with their incident response
              history. Node size indicates involvement.
            </p>
          </div>
          <div className="p-4 bg-background rounded-lg border border-border">
            <div className="flex items-center gap-3 mb-3">
              <Link2 className="w-5 h-5 text-cyan-400" />
              <span className="font-semibold text-foreground">Connections</span>
            </div>
            <p className="text-sm text-muted-foreground">
              Lines represent relationships and incident responses. Thicker lines
              indicate higher priority incidents.
            </p>
          </div>
        </div>
      </div>
    </AppLayout>
  );
}
