"use client";

import { Brain, Database, AlertCircle } from "lucide-react";

interface MemorySourceCardProps {
  title: string;
  count: number;
  icon: "brain" | "database" | "alert";
  trend?: number;
  onClick?: () => void;
}

export function MemorySourceCard({
  title,
  count,
  icon,
  trend,
  onClick,
}: MemorySourceCardProps) {
  const getIcon = () => {
    switch (icon) {
      case "brain":
        return <Brain className="w-6 h-6 text-cyan-400" />;
      case "database":
        return <Database className="w-6 h-6 text-blue-400" />;
      case "alert":
        return <AlertCircle className="w-6 h-6 text-red-400" />;
    }
  };

  return (
    <div
      onClick={onClick}
      className="group bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 hover:border-primary/50 transition-all duration-300 cursor-pointer backdrop-blur-sm hover:bg-card/80"
    >
      <div className="flex items-start justify-between mb-4">
        <div className="p-3 bg-primary/10 rounded-lg group-hover:bg-primary/20 transition-colors">
          {getIcon()}
        </div>
        {trend !== undefined && (
          <span
            className={`text-xs font-semibold px-2 py-1 rounded ${
              trend > 0
                ? "bg-red-500/20 text-red-300"
                : "bg-green-500/20 text-green-300"
            }`}
          >
            {trend > 0 ? "+" : ""}{trend}%
          </span>
        )}
      </div>
      <h3 className="text-sm font-medium text-muted-foreground mb-2">
        {title}
      </h3>
      <p className="text-3xl font-bold text-foreground">{count}</p>
    </div>
  );
}
