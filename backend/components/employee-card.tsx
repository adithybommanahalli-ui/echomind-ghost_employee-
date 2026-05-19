"use client";

import { CheckCircle2, Award } from "lucide-react";

interface EmployeeCardProps {
  name: string;
  role: string;
  avatar: string;
  status: "active" | "alumni";
  incidentsHandled: number;
  avgResolutionTime: number;
}

export function EmployeeCard({
  name,
  role,
  avatar,
  status,
  incidentsHandled,
  avgResolutionTime,
}: EmployeeCardProps) {
  return (
    <div className="group bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 hover:border-primary/50 transition-all duration-300 hover:bg-card/80 backdrop-blur-sm">
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className="w-12 h-12 rounded-full bg-gradient-to-br from-primary to-secondary flex items-center justify-center text-foreground font-bold text-sm">
            {avatar}
          </div>
          <div className="flex-1">
            <h3 className="font-semibold text-foreground">{name}</h3>
            <p className="text-xs text-muted-foreground">{role}</p>
          </div>
        </div>
        {status === "alumni" && (
          <div className="px-2 py-1 bg-amber-500/20 rounded text-xs font-medium text-amber-300 flex items-center gap-1">
            <Award className="w-3 h-3" />
            Alumni
          </div>
        )}
      </div>

      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <span className="text-xs text-muted-foreground flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-primary" />
            Incidents Handled
          </span>
          <span className="font-semibold text-foreground">{incidentsHandled}</span>
        </div>
        <div className="flex items-center justify-between">
          <span className="text-xs text-muted-foreground">Avg Resolution</span>
          <span className="font-semibold text-foreground">
            {avgResolutionTime} min
          </span>
        </div>
      </div>
    </div>
  );
}
