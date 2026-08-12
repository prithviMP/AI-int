"use client";

import { ProgressRail } from "@/components/ui/ProgressRail";

type InterviewProgressProps = {
  questionNumber: number;
  totalQuestions: number;
  topic: string;
  difficulty: string;
};

export function InterviewProgress({
  questionNumber,
  totalQuestions,
  topic,
  difficulty,
}: InterviewProgressProps) {
  return (
    <div className="space-y-3">
      <div className="flex items-baseline justify-between gap-3">
        <p className="font-mono text-sm font-medium text-ink">
          Q {questionNumber} / {totalQuestions}
        </p>
        <p className="font-mono text-xs text-muted">
          {topic} · {difficulty}
        </p>
      </div>
      <ProgressRail current={questionNumber} total={totalQuestions} />
    </div>
  );
}
