"use client";

import { motion } from "motion/react";
import { cn } from "@/lib/utils";

type SpinnerProps = {
  className?: string;
  durationSeconds?: number;
};

/** Rotating ring used for button and page-level loading states. */
export function Spinner({ className, durationSeconds = 0.9 }: SpinnerProps) {
  return (
    <motion.span
      className={cn("inline-block rounded-full border-2", className)}
      animate={{ rotate: 360 }}
      transition={{ repeat: Infinity, duration: durationSeconds, ease: "linear" }}
      aria-hidden
    />
  );
}
