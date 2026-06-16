import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import {
  adminTokenIsValid,
  createAdminToken,
  passwordIsValid,
} from "../lib/admin-auth.js";
import { ANSWER_KEY } from "../lib/answer-key.js";
import {
  calculateScore,
  courseForId,
  sanitizeAnswers,
} from "../lib/score.js";

const password = "test-admin-password";
process.env.ADMIN_PASSWORD_HASH = createHash("sha256")
  .update(password)
  .digest("hex");
process.env.ADMIN_SESSION_SECRET = "test-session-secret-with-enough-entropy";

assert.equal(passwordIsValid(password), true);
assert.equal(passwordIsValid("wrong-password"), false);
assert.equal(adminTokenIsValid(createAdminToken()), true);
assert.equal(adminTokenIsValid("invalid.token"), false);

const pvCourse = courseForId("pharmacovigilance-pharmacoepidemiology");
const perfect = calculateScore(pvCourse, ANSWER_KEY);
assert.equal(perfect.score, 100);
assert.equal(perfect.percentage, 100);
assert.deepEqual(perfect.sectionCorrect, { A: 35, B: 35, C: 30 });

const empty = calculateScore(pvCourse, {});
assert.equal(empty.score, 0);
assert.equal(empty.percentage, 0);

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

const pkCourse = courseForId("clinical-pharmacokinetics-pharmacogenomics");
const pkPerfectAnswers = perfectAnswersFor(pkCourse);
const pkPerfect = calculateScore(pkCourse, sanitizeAnswers(pkCourse, pkPerfectAnswers));
assert.equal(pkPerfect.score, pkCourse.questions.length);
assert.equal(pkPerfect.percentage, 100);

const peCourse = courseForId("pharmacoeconomics");
assert.equal(peCourse.questions.length, 70);
const pePerfectAnswers = perfectAnswersFor(peCourse);
const pePerfect = calculateScore(peCourse, sanitizeAnswers(peCourse, pePerfectAnswers));
assert.equal(pePerfect.score, peCourse.questions.length);
assert.equal(pePerfect.percentage, 100);

console.log("Server scoring and administrator authentication logic passed.");
