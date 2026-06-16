import { COURSES } from "./course-data.generated.js";

function extractNumbers(value) {
  return String(value)
    .replaceAll(",", "")
    .match(/-?\d+(?:\.\d+)?(?:e[+-]?\d+)?/gi)
    ?.map(Number)
    .filter(Number.isFinite) || [];
}

function numericAnswerIsCorrect(question, answer) {
  const expected = question.grading?.expectedNumbers || [];
  const numbers = extractNumbers(answer);
  const used = new Set();
  return expected.every((item) => {
    const index = numbers.findIndex(
      (value, candidateIndex) =>
        !used.has(candidateIndex) && Math.abs(value - item.value) <= item.tolerance,
    );
    if (index === -1) return false;
    used.add(index);
    return true;
  });
}

export function courseForId(courseId) {
  return COURSES[courseId] && !COURSES[courseId].comingSoon
    ? COURSES[courseId]
    : null;
}

export function sanitizeAnswers(course, value) {
  if (!course || !value || typeof value !== "object" || Array.isArray(value)) {
    return {};
  }
  const result = {};
  for (const question of course.questions) {
    const answer = value[question.number] ?? value[String(question.number)];
    if (question.type === "multiple_select") {
      if (Array.isArray(answer)) {
        const cleaned = [...new Set(answer.filter((item) => /^[A-E]$/.test(item)))].sort();
        if (cleaned.length) result[question.number] = cleaned;
      }
    } else if (question.type === "short_answer" || question.type === "written_answer") {
      if (typeof answer === "string" && answer.trim()) {
        result[question.number] = answer.trim().slice(0, 2000);
      }
    } else if (/^[A-E]$/.test(answer)) {
      result[question.number] = answer;
    }
  }
  return result;
}

export function answerIsCorrect(question, answer) {
  if (question.type === "multiple_select") {
    if (!Array.isArray(answer)) return false;
    return [...new Set(answer)].sort().join("") === [...question.answers].sort().join("");
  }
  if (question.type === "short_answer") {
    return numericAnswerIsCorrect(question, answer || "");
  }
  if (question.type === "written_answer") {
    return typeof answer === "string" && answer.trim().length >= (question.grading?.minLength || 1);
  }
  if (question.acceptedAnswers) {
    return question.acceptedAnswers.includes(answer);
  }
  return answer === question.answer;
}

export function calculateScore(course, answers) {
  let correct = 0;
  const sectionCorrect = {};
  const sectionTotals = {};

  for (const question of course.questions) {
    sectionTotals[question.section] = (sectionTotals[question.section] || 0) + 1;
    sectionCorrect[question.section] = sectionCorrect[question.section] || 0;
    if (answerIsCorrect(question, answers[question.number])) {
      correct += 1;
      sectionCorrect[question.section] += 1;
    }
  }

  return {
    score: correct,
    percentage: Math.round((correct / course.questions.length) * 100),
    sectionCorrect,
    sectionTotals,
  };
}
