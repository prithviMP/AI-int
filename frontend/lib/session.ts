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

const SESSION_KEY = "ai-interviewer-session";
const RESULT_ID_KEY = "ai-interviewer-result-id";

function readItem(key: string): string | null {
  if (typeof window === "undefined") return null;
  return sessionStorage.getItem(key);
}

function writeItem(key: string, value: string) {
  if (typeof window === "undefined") return;
  sessionStorage.setItem(key, value);
}

function removeItem(key: string) {
  if (typeof window === "undefined") return;
  sessionStorage.removeItem(key);
}

function readJson<T>(key: string): T | null {
  const raw = readItem(key);
  if (!raw) return null;
  try {
    return JSON.parse(raw) as T;
  } catch {
    return null;
  }
}

export function saveSession(session: InterviewSession) {
  writeItem(SESSION_KEY, JSON.stringify(session));
}

export function loadSession(): InterviewSession | null {
  return readJson<InterviewSession>(SESSION_KEY);
}

export function clearSession() {
  removeItem(SESSION_KEY);
}

export function clearResultId() {
  removeItem(RESULT_ID_KEY);
}

export function clearAllInterviewStorage() {
  clearSession();
  clearResultId();
}

export function saveResultId(interviewId: string) {
  writeItem(RESULT_ID_KEY, interviewId);
}

export function loadResultId(): string | null {
  return readItem(RESULT_ID_KEY);
}
