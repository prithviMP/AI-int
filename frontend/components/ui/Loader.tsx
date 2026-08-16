"use client";

import { Spinner } from "@/components/ui/Spinner";
import { cn } from "@/lib/utils";

type LoaderProps = {
  title?: string;
  subtitle?: string;
  steps?: string[];
  activeStep?: number;
  className?: string;
};

export function Loader({
  title = "Generating questions…",
  subtitle,
  steps,
  activeStep = 0,
  className,
}: LoaderProps) {
  return (
    <div
      className={cn(
        "flex flex-col items-center justify-center gap-4 py-10 text-center",
        className,
      )}
      role="status"
      aria-live="polite"
    >
      <Spinner className="size-8 border-border border-t-accent" />
      <div className="space-y-1">
        <p className="text-base font-medium text-ink">{title}</p>
        {subtitle ? (
          <p className="font-mono text-xs text-muted">{subtitle}</p>
        ) : null}
      </div>
      {steps && steps.length > 0 ? (
        <ol className="mt-2 space-y-2 text-left text-sm text-muted">
          {steps.map((step, i) => (
            <li key={step} className="flex items-center gap-2">
              <span
                className={cn(
                  "inline-block size-2 rounded-full",
                  i <= activeStep ? "bg-accent" : "bg-border",
                )}
              />
              <span className={i <= activeStep ? "text-ink" : undefined}>
                {step}
              </span>
            </li>
          ))}
        </ol>
      ) : null}
    </div>
  );
}
