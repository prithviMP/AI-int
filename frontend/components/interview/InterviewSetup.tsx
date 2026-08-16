"use client";

import { useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { BackgroundDots } from "@/components/ui/BackgroundDots";
import { Button } from "@/components/ui/Button";
import { ChipGroup } from "@/components/ui/ChipGroup";
import { ErrorModal } from "@/components/ui/ErrorModal";
import { Loader } from "@/components/ui/Loader";
import { Card, PageShell } from "@/components/ui/PageShell";
import {
  Difficulty,
  errorMessage,
  startInterview,
  Topic,
} from "@/lib/api";
import { saveSession } from "@/lib/session";

const TOPICS: Topic[] = [
  "DSA",
  "Java",
  "SQL",
  "Low-Level Design",
  "High-Level Design",
];

export function InterviewSetup() {
  const router = useRouter();
  const [topic, setTopic] = useState<Topic>("DSA");
  const [difficulty, setDifficulty] = useState<Difficulty>("medium");
  const [count, setCount] = useState<5 | 10>(5);
  const [starting, setStarting] = useState(false);
  const [loaderStep, setLoaderStep] = useState(0);
  const [error, setError] = useState<string | null>(null);

  const topicOptions = useMemo(
    () =>
      TOPICS.map((t) => ({
        value: t,
        label: t === "Low-Level Design" ? "LLD" : t === "High-Level Design" ? "HLD" : t,
      })),
    [],
  );

  async function handleStart() {
    setStarting(true);
    setLoaderStep(0);
    setError(null);
    const stepTimer = window.setInterval(() => {
      setLoaderStep((s) => Math.min(s + 1, 2));
    }, 700);

    try {
      const res = await startInterview({
        topic,
        difficulty,
        numberOfQuestions: count,
      });
      saveSession({
        interviewId: res.interviewId,
        topic,
        difficulty,
        questionNumber: res.questionNumber,
        totalQuestions: res.totalQuestions,
        question: res.question,
      });
      router.push("/interview");
    } catch (err) {
      setError(
        errorMessage(
          err,
          "The server didn’t respond in time. Check your connection and try again.",
        ),
      );
      setStarting(false);
    } finally {
      window.clearInterval(stepTimer);
    }
  }

  return (
    <PageShell className="relative">
      <BackgroundDots />
      <Card elevated className="relative z-10">
        {starting ? (
          <Loader
            title="Generating questions…"
            subtitle={`${topic} · ${difficulty} · ${count}`}
            steps={["Preparing", "Writing questions", "Ready"]}
            activeStep={loaderStep}
          />
        ) : (
          <div className="space-y-8">
            <header className="space-y-2">
              <h1 className="font-display text-[40px] font-semibold leading-tight tracking-[-0.02em] text-ink">
                AI Interviewer
              </h1>
              <p className="text-base text-muted">
                Technical interviews, one question at a time.
              </p>
            </header>

            <div className="space-y-6">
              <ChipGroup
                label="Topic"
                options={topicOptions}
                value={topic}
                onChange={setTopic}
              />
              <ChipGroup
                label="Difficulty"
                options={[
                  { value: "easy" as const, label: "Easy" },
                  { value: "medium" as const, label: "Medium" },
                  { value: "hard" as const, label: "Hard" },
                ]}
                value={difficulty}
                onChange={setDifficulty}
              />
              <ChipGroup
                label="Questions"
                options={[
                  { value: 5 as const, label: "5" },
                  { value: 10 as const, label: "10" },
                ]}
                value={count}
                onChange={setCount}
              />
            </div>

            <Button type="button" onClick={handleStart}>
              Start interview
            </Button>
          </div>
        )}
      </Card>

      <ErrorModal
        open={Boolean(error)}
        title="Couldn’t start interview"
        message={error || ""}
        onDismiss={() => setError(null)}
        onRetry={() => {
          setError(null);
          void handleStart();
        }}
      />
    </PageShell>
  );
}
