"use client";

import { cn } from "@/lib/utils";

type ChipGroupProps<T extends string | number> = {
  label: string;
  options: { value: T; label: string }[];
  value: T;
  onChange: (value: T) => void;
  columns?: "auto" | "wrap";
};

export function ChipGroup<T extends string | number>({
  label,
  options,
  value,
  onChange,
  columns = "wrap",
}: ChipGroupProps<T>) {
  const groupId = label.toLowerCase().replace(/\s+/g, "-");

  return (
    <fieldset className="space-y-2">
      <legend className="text-sm font-medium text-muted">{label}</legend>
      <div
        role="radiogroup"
        aria-labelledby={`${groupId}-label`}
        className={cn(
          "flex gap-2",
          columns === "wrap" ? "flex-wrap" : "flex-nowrap",
        )}
      >
        <span id={`${groupId}-label`} className="sr-only">
          {label}
        </span>
        {options.map((opt) => {
          const selected = opt.value === value;
          return (
            <button
              key={String(opt.value)}
              type="button"
              role="radio"
              aria-checked={selected}
              onClick={() => onChange(opt.value)}
              className={cn(
                "min-h-11 rounded-[var(--radius-sm)] border px-3 py-2 text-sm font-medium transition-colors duration-150",
                selected
                  ? "border-accent bg-accent-soft text-ink"
                  : "border-border bg-surface text-muted hover:bg-bg",
              )}
            >
              {opt.label}
            </button>
          );
        })}
      </div>
    </fieldset>
  );
}
