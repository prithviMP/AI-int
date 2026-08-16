"use client";

import type { ReactNode } from "react";
import { cn } from "@/lib/utils";

type PageShellProps = {
  children: ReactNode;
  className?: string;
};

/** Centered full-height page wrapper shared by every route. */
export function PageShell({ children, className }: PageShellProps) {
  return (
    <div
      className={cn(
        "flex min-h-full flex-1 items-center justify-center px-6 py-10",
        className,
      )}
    >
      {children}
    </div>
  );
}

type CardProps = {
  children: ReactNode;
  className?: string;
  elevated?: boolean;
};

/** Bordered surface card constrained to the shared 640px content width. */
export function Card({ children, className, elevated = false }: CardProps) {
  return (
    <div
      className={cn(
        "w-full max-w-[640px] rounded-[var(--radius-lg)] border border-border bg-surface p-8",
        elevated && "shadow-[0_1px_2px_rgba(11,18,32,0.04)]",
        className,
      )}
    >
      {children}
    </div>
  );
}
