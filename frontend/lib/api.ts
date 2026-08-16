export type Topic =
  | "DSA"
  | "Java"
  | "SQL"
  | "Low-Level Design"
  | "High-Level Design";

export type Difficulty = "easy" | "medium" | "hard";

export type PublicQuestion = {
  id: number;
  text: string;
  options: string[];
};

export type StartInterviewResponse = {
  interviewId: string;
  question: PublicQuestion;
  questionNumber: number;
  totalQuestions: number;
};

export type AnswerResponse = {
  correct: boolean;
  score: number;
  feedback: string;
  completed: boolean;
  questionNumber?: number | null;
  totalQuestions?: number | null;
  nextQuestion?: PublicQuestion | null;
};

export type Assessment = {
  summary: string;
  strengths: string[];
  areasToImprove: string[];
  recommendation: string;
};

export type ResultResponse = {
  score: number;
  total: number;
  percentage: number;
  topic: string;
  difficulty: string;
  assessment: Assessment;
};

const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(
  /\/$/,
  "",
);

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

/** Message from a thrown API error, falling back for non-API failures. */
export function errorMessage(err: unknown, fallback: string): string {
  return err instanceof ApiError ? err.message : fallback;
}

export function isNotFound(err: unknown): boolean {
  return err instanceof ApiError && err.status === 404;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_URL}${path}`, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...(init?.headers || {}),
      },
    });
  } catch {
    throw new ApiError("Could not reach the interview server.", 0);
  }

  if (!res.ok) {
    let detail = "Something went wrong.";
    try {
      const data = (await res.json()) as { detail?: string };
      if (typeof data.detail === "string") detail = data.detail;
    } catch {
      /* ignore */
    }
    throw new ApiError(detail, res.status);
  }

  return res.json() as Promise<T>;
}

export function startInterview(body: {
  topic: Topic;
  difficulty: Difficulty;
  numberOfQuestions: 5 | 10;
}) {
  return request<StartInterviewResponse>("/api/interview/start", {
    method: "POST",
    body: JSON.stringify(body),
  });
}

export function submitAnswer(
  interviewId: string,
  body: { questionId: number; answer: number },
) {
  return request<AnswerResponse>(`/api/interview/${interviewId}/answer`, {
    method: "POST",
    body: JSON.stringify(body),
  });
}

export function getResult(interviewId: string) {
  return request<ResultResponse>(`/api/interview/${interviewId}/result`);
}
