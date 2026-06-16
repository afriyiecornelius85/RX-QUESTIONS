import { COURSES } from "../lib/course-data.generated.js";
import {
  calculateScore,
  sanitizeAnswers,
} from "../lib/score.js";

const issues = [];

function perfectAnswersFor(course) {
  return Object.fromEntries(course.questions.map((question) => {
    if (question.type === "multiple_select") return [question.number, question.answers];
    if (question.type === "short_answer") {
      return [
        question.number,
        question.grading.expectedNumbers
          .map((item) => `${item.label}: ${item.value}`)
          .join("; "),
      ];
    }
    if (question.type === "written_answer") return [question.number, question.expected];
    return [question.number, question.answer];
  }));
}

function sectionTotalsFor(course) {
  return course.questions.reduce((totals, question) => {
    totals[question.section] = (totals[question.section] || 0) + 1;
    return totals;
  }, {});
}

const activeCourses = Object.values(COURSES).filter((course) => !course.comingSoon);

for (const course of activeCourses) {
  if (!course.questions?.length) {
    issues.push(`${course.id}: no questions`);
    continue;
  }

  const statusNumber = Number((course.statusLabel || "").match(/\d+/)?.[0]);
  if (statusNumber !== course.questions.length) {
    issues.push(`${course.id}: status label does not match question count`);
  }

  course.questions.forEach((question, index) => {
    if (question.number !== index + 1) {
      issues.push(`${course.id} q${question.number}: sequence mismatch at ${index + 1}`);
    }
    if (!question.prompt) {
      issues.push(`${course.id} q${question.number}: missing prompt`);
    }

    if (question.type === "short_answer") {
      if (!question.grading?.expectedNumbers?.length) {
        issues.push(`${course.id} q${question.number}: short answer has no numeric key`);
      }
      return;
    }

    if (question.type === "written_answer") {
      if (!question.grading?.minLength) {
        issues.push(`${course.id} q${question.number}: written answer missing minLength`);
      }
      return;
    }

    const choiceKeys = (question.choices || []).map((choice) => choice.key);
    if (!choiceKeys.length) {
      issues.push(`${course.id} q${question.number}: missing choices`);
    }
    if (new Set(choiceKeys).size !== choiceKeys.length) {
      issues.push(`${course.id} q${question.number}: duplicate choice keys`);
    }
    if (question.type === "multiple_select") {
      for (const answer of question.answers || []) {
        if (!choiceKeys.includes(answer)) {
          issues.push(`${course.id} q${question.number}: multiple-select answer ${answer} not in choices`);
        }
      }
    } else if (!choiceKeys.includes(question.answer)) {
      issues.push(`${course.id} q${question.number}: answer ${question.answer} not in choices`);
    }
  });

  const perfectScore = calculateScore(
    course,
    sanitizeAnswers(course, perfectAnswersFor(course)),
  );
  const emptyScore = calculateScore(course, {});

  if (perfectScore.score !== course.questions.length || perfectScore.percentage !== 100) {
    issues.push(`${course.id}: perfect score failed`);
  }
  if (emptyScore.score !== 0 || emptyScore.percentage !== 0) {
    issues.push(`${course.id}: empty score failed`);
  }

  console.log(JSON.stringify({
    course: course.id,
    questions: course.questions.length,
    sections: sectionTotalsFor(course),
    perfectScore: perfectScore.score,
    emptyScore: emptyScore.score,
  }));
}

if (issues.length) {
  console.error(JSON.stringify(issues, null, 2));
  process.exit(1);
}

console.log(`Course audit passed for ${activeCourses.length} active courses.`);
