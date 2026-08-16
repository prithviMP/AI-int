export type InterviewSession = {
  interviewId: string;
  topic: string;
  difficulty: string;
  questionNumber: number;
  totalQuestions: number;
  question: {
    id: number;
    text: string;
    options: string[];
  };
};

const KEY = "ai-interviewer-session";
const RESULT_KEY = "ai-interviewer-result-id";

export class SessionStorageError extends Error {
  constructor(message: string, options?: { cause?: unknown }) {
    super(message, options);
    this.name = "SessionStorageError";
  }
}

function isInterviewSession(value: unknown): value is InterviewSession {
  if (typeof value !== "object" || value === null) return false;
  const s = value as Partial<InterviewSession>;
  return (
    typeof s.interviewId === "string" &&
    typeof s.topic === "string" &&
    typeof s.difficulty === "string" &&
    typeof s.questionNumber === "number" &&
    typeof s.totalQuestions === "number" &&
    typeof s.question === "object" &&
    s.question !== null &&
    typeof s.question.id === "number" &&
    typeof s.question.text === "string" &&
    Array.isArray(s.question.options)
  );
}

export function saveSession(session: InterviewSession) {
  if (typeof window === "undefined") return;
  try {
    sessionStorage.setItem(KEY, JSON.stringify(session));
  } catch (err) {
    // Private-browsing or quota failures would otherwise lose the interview
    // silently and land the user on an empty question page.
    console.error("Could not persist interview session", err);
    throw new SessionStorageError(
      "Could not save your interview session. Check your browser storage settings.",
      { cause: err },
    );
  }
}

export function loadSession(): InterviewSession | null {
  if (typeof window === "undefined") return null;
  const raw = sessionStorage.getItem(KEY);
  if (!raw) return null;
  let parsed: unknown;
  try {
    parsed = JSON.parse(raw);
  } catch (err) {
    console.error("Discarding unparseable interview session", err);
    clearSession();
    return null;
  }
  if (!isInterviewSession(parsed)) {
    console.error("Discarding interview session with unexpected shape", parsed);
    clearSession();
    return null;
  }
  return parsed;
}

export function clearSession() {
  if (typeof window === "undefined") return;
  sessionStorage.removeItem(KEY);
}

export function clearResultId() {
  if (typeof window === "undefined") return;
  sessionStorage.removeItem(RESULT_KEY);
}

export function clearAllInterviewStorage() {
  clearSession();
  clearResultId();
}

export function saveResultId(interviewId: string) {
  if (typeof window === "undefined") return;
  try {
    sessionStorage.setItem(RESULT_KEY, interviewId);
  } catch (err) {
    console.error("Could not persist interview result id", err);
    throw new SessionStorageError(
      "Could not save your result. Check your browser storage settings.",
      { cause: err },
    );
  }
}

export function loadResultId(): string | null {
  if (typeof window === "undefined") return null;
  return sessionStorage.getItem(RESULT_KEY);
}
