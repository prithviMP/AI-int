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

export function saveSession(session: InterviewSession) {
  if (typeof window === "undefined") return;
  sessionStorage.setItem(KEY, JSON.stringify(session));
}

export function loadSession(): InterviewSession | null {
  if (typeof window === "undefined") return null;
  const raw = sessionStorage.getItem(KEY);
  if (!raw) return null;
  try {
    return JSON.parse(raw) as InterviewSession;
  } catch {
    return null;
  }
}

export function clearSession() {
  if (typeof window === "undefined") return;
  sessionStorage.removeItem(KEY);
}

export function clearResultId() {
  if (typeof window === "undefined") return;
  sessionStorage.removeItem("ai-interviewer-result-id");
}

export function clearAllInterviewStorage() {
  clearSession();
  clearResultId();
}

export function saveResultId(interviewId: string) {
  if (typeof window === "undefined") return;
  sessionStorage.setItem("ai-interviewer-result-id", interviewId);
}

export function loadResultId(): string | null {
  if (typeof window === "undefined") return null;
  return sessionStorage.getItem("ai-interviewer-result-id");
}
