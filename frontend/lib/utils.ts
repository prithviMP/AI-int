import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

/** Border/background classes for selectable radio-style surfaces. */
export function selectableSurface(selected: boolean) {
  return selected
    ? "border-accent bg-accent-soft"
    : "border-border bg-surface hover:bg-bg";
}
