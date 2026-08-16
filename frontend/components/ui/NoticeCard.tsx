"use client";

import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/Button";
import { Card, PageShell } from "@/components/ui/PageShell";

type NoticeCardProps = {
  title: string;
  message: string;
  actionLabel?: string;
  href?: string;
};

/** Full-page terminal state with a single navigation action. */
export function NoticeCard({
  title,
  message,
  actionLabel = "Back to setup",
  href = "/",
}: NoticeCardProps) {
  const router = useRouter();

  return (
    <PageShell>
      <Card className="text-center">
        <h1 className="font-display text-2xl font-semibold text-ink">{title}</h1>
        <p className="mt-2 text-sm text-muted">{message}</p>
        <div className="mt-6">
          <Button type="button" onClick={() => router.push(href)}>
            {actionLabel}
          </Button>
        </div>
      </Card>
    </PageShell>
  );
}
