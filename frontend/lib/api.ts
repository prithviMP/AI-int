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
  /** True when AI generation failed and the summary is a heuristic fallback. */
  degraded?: boolean;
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

  constructor(message: string, status: number, options?: { cause?: unknown }) {
    super(message, options);
    this.name = "ApiError";
    this.status = status;
  }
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
  } catch (err) {
    console.error(`Network request to ${path} failed`, err);
    throw new ApiError("Could not reach the interview server.", 0, { cause: err });
  }

  if (!res.ok) {
    let detail = "Something went wrong.";
    let cause: unknown;
    try {
      const data = (await res.json()) as { detail?: string };
      if (typeof data.detail === "string") detail = data.detail;
    } catch (err) {
      // Non-JSON error body (proxy or gateway page): keep the generic detail,
      // but retain and log the parse failure so it stays diagnosable.
      cause = err;
      console.error(`Could not parse error body from ${path}`, err);
    }
    throw new ApiError(detail, res.status, { cause });
  }

  try {
    return (await res.json()) as T;
  } catch (err) {
    console.error(`Could not parse response body from ${path}`, err);
    throw new ApiError("The server returned an unreadable response.", res.status, {
      cause: err,
    });
  }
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
