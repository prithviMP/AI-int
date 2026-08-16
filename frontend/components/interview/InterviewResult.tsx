"use client";

import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/Button";
import type { ResultResponse } from "@/lib/api";
import { clearAllInterviewStorage } from "@/lib/session";
import { cn } from "@/lib/utils";

type InterviewResultProps = {
  result: ResultResponse;
};

export function InterviewResult({ result }: InterviewResultProps) {
  const router = useRouter();
  const pctClass =
    result.percentage >= 80
      ? "text-success"
      : result.percentage < 50
        ? "text-warning"
        : "text-ink";

  return (
    <div className="space-y-8">
      <header className="space-y-1">
        <h1 className="font-display text-[28px] font-semibold tracking-[-0.02em] text-ink">
          Interview result
        </h1>
        <p className="font-mono text-xs text-muted">
          {result.topic} · {result.difficulty} · {result.total} questions
        </p>
      </header>

      <div className="grid grid-cols-3 gap-3 border-y border-border py-5">
        <div className="text-center">
          <p className="font-mono text-xl font-semibold text-ink">
            {result.score} / {result.total}
          </p>
          <p className="mt-1 text-xs text-muted">Score</p>
        </div>
        <div className="text-center">
          <p className={cn("font-mono text-xl font-semibold", pctClass)}>
            {result.percentage}%
          </p>
          <p className="mt-1 text-xs text-muted">Percent</p>
        </div>
        <div className="text-center">
          <p className="font-mono text-xl font-semibold text-ink">
            {result.score} right
          </p>
          <p className="mt-1 text-xs text-muted">Correct</p>
        </div>
      </div>

      {result.assessment.degraded ? (
        <p className="rounded-[var(--radius-md)] border border-border bg-bg px-4 py-3 text-sm text-warning">
          AI assessment was unavailable, so this summary is generated from your
          score alone.
        </p>
      ) : null}

      <p className="text-sm text-muted">{result.assessment.summary}</p>

      <section className="space-y-2">
        <h2 className="text-lg font-semibold text-ink">Strengths</h2>
        <ul className="list-disc space-y-1 pl-5 text-sm text-ink">
          {result.assessment.strengths.map((s) => (
            <li key={s}>{s}</li>
          ))}
        </ul>
      </section>

      <section className="space-y-2">
        <h2 className="text-lg font-semibold text-ink">Areas to improve</h2>
        <ul className="list-disc space-y-1 pl-5 text-sm text-ink">
          {result.assessment.areasToImprove.map((a) => (
            <li key={a}>{a}</li>
          ))}
        </ul>
      </section>

      <section className="space-y-2">
        <h2 className="text-lg font-semibold text-ink">Recommendation</h2>
        <p className="text-sm leading-relaxed text-ink">
          {result.assessment.recommendation}
        </p>
      </section>

      <Button
        type="button"
        onClick={() => {
          clearAllInterviewStorage();
          router.push("/");
        }}
      >
        Start another interview
      </Button>
    </div>
  );
}
