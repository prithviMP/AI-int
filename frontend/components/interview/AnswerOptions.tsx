"use client";

import { cn } from "@/lib/utils";

const LETTERS = ["A", "B", "C", "D"] as const;

type AnswerOptionsProps = {
  options: string[];
  selected: number | null;
  onSelect: (index: number) => void;
  disabled?: boolean;
};

export function AnswerOptions({
  options,
  selected,
  onSelect,
  disabled,
}: AnswerOptionsProps) {
  return (
    <div role="radiogroup" aria-label="Answer options" className="space-y-2">
      {options.map((option, index) => {
        const isSelected = selected === index;
        return (
          <button
            key={`${index}-${option}`}
            type="button"
            role="radio"
            aria-checked={isSelected}
            disabled={disabled}
            onClick={() => onSelect(index)}
            className={cn(
              "flex min-h-11 w-full items-start gap-3 rounded-[var(--radius-md)] border px-4 py-3 text-left transition-colors duration-150 disabled:cursor-not-allowed disabled:opacity-60",
              isSelected
                ? "border-accent bg-accent-soft"
                : "border-border bg-surface hover:bg-bg",
            )}
          >
            <span className="font-mono text-sm font-medium text-muted">
              {LETTERS[index] ?? index + 1}
            </span>
            <span className="text-sm text-ink">{option}</span>
          </button>
        );
      })}
    </div>
  );
}
