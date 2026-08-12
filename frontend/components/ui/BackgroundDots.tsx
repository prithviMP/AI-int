"use client";

import { cn } from "@/lib/utils";

type BackgroundDotsProps = {
  className?: string;
};

/** Low-opacity dot grid — Aceternity-inspired, restyled for design.md */
export function BackgroundDots({ className }: BackgroundDotsProps) {
  return (
    <div
      aria-hidden
      className={cn("pointer-events-none absolute inset-0 overflow-hidden", className)}
    >
      <div
        className="absolute inset-0 opacity-[0.06]"
        style={{
          backgroundImage:
            "radial-gradient(circle, var(--ink) 1px, transparent 1px)",
          backgroundSize: "20px 20px",
        }}
      />
    </div>
  );
}
