"use client";

import { useEffect, useState } from "react";
import { InterviewResult } from "@/components/interview/InterviewResult";
import { Loader } from "@/components/ui/Loader";
import { NoticeCard } from "@/components/ui/NoticeCard";
import { Card, PageShell } from "@/components/ui/PageShell";
import {
  errorMessage,
  getResult,
  isNotFound,
  type ResultResponse,
} from "@/lib/api";
import { clearSession, loadResultId } from "@/lib/session";

export default function ResultPage() {
  const [result, setResult] = useState<ResultResponse | null>(null);
  const [missing, setMissing] = useState(false);
  const [error, setError] = useState<string | null>(null);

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
        if (isNotFound(err)) {
          setMissing(true);
        } else {
          setError(errorMessage(err, "Failed to load interview result."));
        }
      }
    })();

    return () => {
      cancelled = true;
    };
  }, []);

  if (missing) {
    return (
      <NoticeCard
        title="Interview not found"
        message="This session may have expired or the server restarted."
      />
    );
  }

  if (error) {
    return <NoticeCard title="Couldn’t load result" message={error} />;
  }

  if (!result) {
    return (
      <PageShell>
        <Card>
          <Loader title="Preparing your assessment…" />
        </Card>
      </PageShell>
    );
  }

  return (
    <PageShell>
      <Card elevated className="p-6 sm:p-8">
        <InterviewResult result={result} />
      </Card>
    </PageShell>
  );
}
