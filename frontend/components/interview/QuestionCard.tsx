"use client";

import { AnswerOptions } from "@/components/interview/AnswerOptions";
import { InterviewProgress } from "@/components/interview/InterviewProgress";

type QuestionCardProps = {
  questionNumber: number;
  totalQuestions: number;
  topic: string;
  difficulty: string;
  text: string;
  options: string[];
  selected: number | null;
  onSelect: (index: number) => void;
  disabled?: boolean;
};

export function QuestionCard({
  questionNumber,
  totalQuestions,
  topic,
  difficulty,
  text,
  options,
  selected,
  onSelect,
  disabled,
}: QuestionCardProps) {
  return (
    <div className="space-y-6">
      <InterviewProgress
        questionNumber={questionNumber}
        totalQuestions={totalQuestions}
        topic={topic}
        difficulty={difficulty}
      />
      <p className="text-base leading-relaxed text-ink sm:text-lg">{text}</p>
      <AnswerOptions
        options={options}
        selected={selected}
        onSelect={onSelect}
        disabled={disabled}
      />
    </div>
  );
}
