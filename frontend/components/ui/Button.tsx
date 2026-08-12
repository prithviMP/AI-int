"use client";

import { motion } from "motion/react";
import { ButtonHTMLAttributes, forwardRef, useState } from "react";
import { cn } from "@/lib/utils";

type ButtonVariant = "primary" | "secondary";
type ButtonStatus = "idle" | "loading" | "success";

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: ButtonVariant;
  status?: ButtonStatus;
  loadingLabel?: string;
  successLabel?: string;
};

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  function Button(
    {
      className,
      variant = "primary",
      status = "idle",
      loadingLabel = "Loading…",
      successLabel = "Done",
      children,
      disabled,
      ...props
    },
    ref,
  ) {
    const isBusy = status === "loading" || status === "success";
    const label =
      status === "loading"
        ? loadingLabel
        : status === "success"
          ? successLabel
          : children;

    return (
      <button
        ref={ref}
        disabled={disabled || isBusy}
        className={cn(
          "relative inline-flex w-full items-center justify-center gap-2 rounded-[var(--radius-md)] px-4 py-3 text-sm font-medium transition-colors duration-150 disabled:cursor-not-allowed disabled:opacity-40",
          variant === "primary" &&
            "bg-accent text-white hover:bg-accent-hover",
          variant === "secondary" &&
            "border border-border bg-surface text-ink hover:bg-bg",
          className,
        )}
        {...props}
      >
        {status === "loading" && (
          <motion.span
            className="inline-block size-4 rounded-full border-2 border-white/40 border-t-white"
            animate={{ rotate: 360 }}
            transition={{ repeat: Infinity, duration: 0.8, ease: "linear" }}
            aria-hidden
          />
        )}
        <span>{label}</span>
      </button>
    );
  },
);

export function useButtonStatus() {
  const [status, setStatus] = useState<ButtonStatus>("idle");
  return { status, setStatus };
}
