"use client";

import { useEffect, useState } from "react";
import { Sparkles } from "lucide-react";

interface AIResponsePanelProps {
  title: string;
  initialText: string;
  isLoading?: boolean;
  autoPlay?: boolean;
}

export function AIResponsePanel({
  title,
  initialText,
  isLoading = false,
  autoPlay = true,
}: AIResponsePanelProps) {
  const [displayedText, setDisplayedText] = useState("");
  const [isTyping, setIsTyping] = useState(autoPlay);

  useEffect(() => {
    if (!isTyping) {
      setDisplayedText(initialText);
      return;
    }

    let index = 0;
    const interval = setInterval(() => {
      if (index < initialText.length) {
        setDisplayedText(initialText.slice(0, index + 1));
        index++;
      } else {
        setIsTyping(false);
        clearInterval(interval);
      }
    }, 20);

    return () => clearInterval(interval);
  }, [initialText, isTyping]);

  return (
    <div className="bg-gradient-to-br from-card to-card/50 border border-border rounded-lg p-6 backdrop-blur-sm">
      <div className="flex items-center gap-2 mb-4">
        <Sparkles className="w-5 h-5 text-secondary" />
        <h3 className="text-lg font-semibold text-foreground">{title}</h3>
        {isLoading && (
          <div className="ml-auto flex gap-1">
            <div className="w-2 h-2 bg-secondary rounded-full animate-pulse" />
            <div className="w-2 h-2 bg-secondary rounded-full animate-pulse animation-delay-100" />
            <div className="w-2 h-2 bg-secondary rounded-full animate-pulse animation-delay-200" />
          </div>
        )}
      </div>
      <p className="text-muted-foreground leading-relaxed min-h-24">
        {displayedText}
        {isTyping && <span className="animate-pulse">▌</span>}
      </p>
    </div>
  );
}
