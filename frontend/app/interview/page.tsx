"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { QuestionCard } from "@/components/interview/QuestionCard";
import { Button } from "@/components/ui/Button";
import { ErrorModal } from "@/components/ui/ErrorModal";
import { ApiError, submitAnswer } from "@/lib/api";
import {
  SessionStorageError,
  clearSession,
  loadSession,
  saveResultId,
  saveSession,
  type InterviewSession,
} from "@/lib/session";

export default function InterviewPage() {
  const router = useRouter();
  const [session, setSession] = useState<InterviewSession | null>(null);
  const [selected, setSelected] = useState<number | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [missing, setMissing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const existing = loadSession();
    if (!existing) {
      setMissing(true);
      return;
    }
    setSession(existing);
  }, []);

  async function handleSubmit() {
    if (!session || selected === null) return;
    setSubmitting(true);
    setError(null);
    try {
      const res = await submitAnswer(session.interviewId, {
        questionId: session.question.id,
        answer: selected,
      });

      if (res.completed) {
        saveResultId(session.interviewId);
        clearSession();
        router.push("/result");
        return;
      }

      if (!res.nextQuestion || res.questionNumber == null || res.totalQuestions == null) {
        throw new ApiError("Invalid response from server.", 500);
      }

      const next: InterviewSession = {
        ...session,
        questionNumber: res.questionNumber,
        totalQuestions: res.totalQuestions,
        question: res.nextQuestion,
      };
      saveSession(next);
      setSession(next);
      setSelected(null);
    } catch (err) {
      if (err instanceof ApiError && err.status === 404) {
        setMissing(true);
        clearSession();
      } else if (err instanceof ApiError || err instanceof SessionStorageError) {
        setError(err.message);
      } else {
        console.error("Unexpected failure submitting answer", err);
        setError("Failed to submit answer.");
      }
    } finally {
      setSubmitting(false);
    }
  }

  if (missing) {
    return (
      <div className="flex min-h-full flex-1 items-center justify-center px-6 py-10">
        <div className="w-full max-w-[640px] rounded-[var(--radius-lg)] border border-border bg-surface p-8 text-center">
          <h1 className="font-display text-2xl font-semibold text-ink">
            Interview not found
          </h1>
          <p className="mt-2 text-sm text-muted">
            This session may have expired or the server restarted.
          </p>
          <div className="mt-6">
            <Button type="button" onClick={() => router.push("/")}>
              Back to setup
            </Button>
          </div>
        </div>
      </div>
    );
  }

  if (!session) {
    return (
      <div className="flex min-h-full flex-1 items-center justify-center px-6 py-10">
        <p className="text-sm text-muted">Loading interview…</p>
      </div>
    );
  }

  return (
    <div className="flex min-h-full flex-1 items-center justify-center px-6 py-10">
      <div className="w-full max-w-[640px] rounded-[var(--radius-lg)] border border-border bg-surface p-6 shadow-[0_1px_2px_rgba(11,18,32,0.04)] sm:p-8">
        <QuestionCard
          questionNumber={session.questionNumber}
          totalQuestions={session.totalQuestions}
          topic={session.topic}
          difficulty={session.difficulty}
          text={session.question.text}
          options={session.question.options}
          selected={selected}
          onSelect={setSelected}
          disabled={submitting}
        />
        <div className="mt-8">
          <Button
            type="button"
            onClick={handleSubmit}
            disabled={selected === null}
            status={submitting ? "loading" : "idle"}
            loadingLabel="Evaluating…"
          >
            Submit answer
          </Button>
        </div>
      </div>

      <ErrorModal
        open={Boolean(error)}
        title="Couldn’t submit answer"
        message={error || ""}
        onDismiss={() => setError(null)}
        onRetry={() => {
          setError(null);
          void handleSubmit();
        }}
      />
    </div>
  );
}
