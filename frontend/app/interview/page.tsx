"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { QuestionCard } from "@/components/interview/QuestionCard";
import { Button } from "@/components/ui/Button";
import { ErrorModal } from "@/components/ui/ErrorModal";
import { NoticeCard } from "@/components/ui/NoticeCard";
import { Card, PageShell } from "@/components/ui/PageShell";
import {
  ApiError,
  errorMessage,
  isNotFound,
  submitAnswer,
} from "@/lib/api";
import {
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
      if (isNotFound(err)) {
        setMissing(true);
        clearSession();
      } else {
        setError(errorMessage(err, "Failed to submit answer."));
      }
    } finally {
      setSubmitting(false);
    }
  }

  if (missing) {
    return (
      <NoticeCard
        title="Interview not found"
        message="This session may have expired or the server restarted."
      />
    );
  }

  if (!session) {
    return (
      <PageShell>
        <p className="text-sm text-muted">Loading interview…</p>
      </PageShell>
    );
  }

  return (
    <PageShell>
      <Card elevated className="p-6 sm:p-8">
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
      </Card>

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
    </PageShell>
  );
}
