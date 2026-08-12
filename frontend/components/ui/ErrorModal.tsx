"use client";

import { useEffect } from "react";
import { Button } from "@/components/ui/Button";

type ErrorModalProps = {
  open: boolean;
  title: string;
  message: string;
  onDismiss: () => void;
  onRetry?: () => void;
};

export function ErrorModal({
  open,
  title,
  message,
  onDismiss,
  onRetry,
}: ErrorModalProps) {
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onDismiss();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onDismiss]);

  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-ink/40 p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="error-modal-title"
    >
      <div className="w-full max-w-md rounded-[var(--radius-lg)] border border-border bg-surface p-6 shadow-[0_1px_2px_rgba(11,18,32,0.04)]">
        <h2 id="error-modal-title" className="font-display text-xl font-semibold text-ink">
          {title}
        </h2>
        <p className="mt-2 text-sm text-muted">{message}</p>
        <div className="mt-6 flex flex-col gap-2 sm:flex-row sm:justify-end">
          <Button type="button" variant="secondary" onClick={onDismiss} className="sm:w-auto">
            Dismiss
          </Button>
          {onRetry ? (
            <Button type="button" variant="primary" onClick={onRetry} className="sm:w-auto">
              Try again
            </Button>
          ) : null}
        </div>
      </div>
    </div>
  );
}
