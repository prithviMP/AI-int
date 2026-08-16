"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { InterviewResult } from "@/components/interview/InterviewResult";
import { Button } from "@/components/ui/Button";
import { Loader } from "@/components/ui/Loader";
import { ApiError, getResult, type ResultResponse } from "@/lib/api";
import { clearSession, loadResultId } from "@/lib/session";

export default function ResultPage() {
  const router = useRouter();
  const [result, setResult] = useState<ResultResponse | null>(null);
  const [missing, setMissing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const id = loadResultId();
    if (!id) {
      setMissing(true);
      return;
    }

    let cancelled = false;
    (async () => {
      try {
        const data = await getResult(id);
        if (!cancelled) {
          setResult(data);
          clearSession();
        }
      } catch (err) {
        if (cancelled) return;
        if (err instanceof ApiError && err.status === 404) {
          setMissing(true);
        } else if (err instanceof ApiError) {
          setError(err.message);
        } else {
          console.error("Unexpected failure loading interview result", err);
          setError("Failed to load interview result.");
        }
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [attempt]);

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

  if (error) {
    return (
      <div className="flex min-h-full flex-1 items-center justify-center px-6 py-10">
        <div className="w-full max-w-[640px] rounded-[var(--radius-lg)] border border-border bg-surface p-8 text-center">
          <h1 className="font-display text-2xl font-semibold text-ink">
            Couldn’t load result
          </h1>
          <p className="mt-2 text-sm text-muted">{error}</p>
          <div className="mt-6 flex flex-col gap-2 sm:flex-row sm:justify-center">
            <Button
              type="button"
              onClick={() => {
                setError(null);
                setAttempt((a) => a + 1);
              }}
              className="sm:w-auto"
            >
              Try again
            </Button>
            <Button
              type="button"
              variant="secondary"
              onClick={() => router.push("/")}
              className="sm:w-auto"
            >
              Back to setup
            </Button>
          </div>
        </div>
      </div>
    );
  }

  if (!result) {
    return (
      <div className="flex min-h-full flex-1 items-center justify-center px-6 py-10">
        <div className="w-full max-w-[640px] rounded-[var(--radius-lg)] border border-border bg-surface p-8">
          <Loader title="Preparing your assessment…" />
        </div>
      </div>
    );
  }

  return (
    <div className="flex min-h-full flex-1 items-center justify-center px-6 py-10">
      <div className="w-full max-w-[640px] rounded-[var(--radius-lg)] border border-border bg-surface p-6 shadow-[0_1px_2px_rgba(11,18,32,0.04)] sm:p-8">
        <InterviewResult result={result} />
      </div>
    </div>
  );
}
