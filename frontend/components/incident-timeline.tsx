"use client";

import { AlertCircle, CheckCircle2, MessageSquare, Zap } from "lucide-react";

interface TimelineEvent {
  time: string;
  event: string;
  type: "alert" | "response" | "investigation" | "mitigation" | "recovery";
}

interface IncidentTimelineProps {
  events: TimelineEvent[];
}

export function IncidentTimeline({ events }: IncidentTimelineProps) {
  const getIcon = (type: TimelineEvent["type"]) => {
    switch (type) {
      case "alert":
        return <AlertCircle className="w-5 h-5 text-red-400" />;
      case "response":
        return <MessageSquare className="w-5 h-5 text-blue-400" />;
      case "investigation":
        return <Zap className="w-5 h-5 text-yellow-400" />;
      case "mitigation":
        return <Zap className="w-5 h-5 text-orange-400" />;
      case "recovery":
        return <CheckCircle2 className="w-5 h-5 text-green-400" />;
    }
  };

  const getColor = (type: TimelineEvent["type"]) => {
    switch (type) {
      case "alert":
        return "border-red-400/30 bg-red-400/5";
      case "response":
        return "border-blue-400/30 bg-blue-400/5";
      case "investigation":
        return "border-yellow-400/30 bg-yellow-400/5";
      case "mitigation":
        return "border-orange-400/30 bg-orange-400/5";
      case "recovery":
        return "border-green-400/30 bg-green-400/5";
    }
  };

  return (
    <div className="space-y-4">
      {events.map((event, index) => (
        <div key={index} className="flex gap-4">
          <div className="flex flex-col items-center">
            <div className="p-2 rounded-full bg-card border border-border">
              {getIcon(event.type)}
            </div>
            {index < events.length - 1 && (
              <div className="w-0.5 h-12 bg-gradient-to-b from-border to-transparent mt-2" />
            )}
          </div>
          <div className="flex-1 pt-1">
            <div className={`border rounded-lg p-3 ${getColor(event.type)}`}>
              <div className="flex items-center justify-between mb-1">
                <span className="text-xs font-semibold text-primary">
                  {event.time}
                </span>
                <span className="text-xs text-muted-foreground capitalize">
                  {event.type}
                </span>
              </div>
              <p className="text-sm text-foreground">{event.event}</p>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}
