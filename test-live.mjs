import assert from "node:assert/strict";
import { randomUUID } from "node:crypto";
import { ANSWER_KEY } from "../lib/answer-key.js";

const baseUrl = process.env.TEST_BASE_URL || "https://rx27questionsbank.vercel.app";
const adminPassword = process.env.ADMIN_TEST_PASSWORD;
if (!adminPassword) {
  throw new Error("ADMIN_TEST_PASSWORD is required.");
}

const attemptId = randomUUID();
const common = {
  attemptId,
  candidate: "System Verification",
  courseId: "pharmacovigilance-pharmacoepidemiology",
  startedAt: new Date().toISOString(),
};

async function post(path, body, headers = {}) {
  const response = await fetch(`${baseUrl}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json", ...headers },
    body: JSON.stringify(body),
  });
  const data = await response.json();
  return { response, data };
}

const unauthorized = await fetch(`${baseUrl}/api/admin-results`);
assert.equal(unauthorized.status, 401);

let result = await post("/api/attempt", {
  ...common,
  action: "start",
  answered: 0,
  currentQuestion: 1,
});
assert.equal(result.response.status, 200);

result = await post("/api/attempt", {
  ...common,
  action: "progress",
  answered: 12,
  currentQuestion: 13,
});
assert.equal(result.response.status, 200);

result = await post("/api/attempt", {
  ...common,
  action: "complete",
  answers: ANSWER_KEY,
});
assert.equal(result.response.status, 200);
assert.equal(result.data.score, 100);

const login = await post("/api/admin-login", { password: adminPassword });
assert.equal(login.response.status, 200);
assert.ok(login.data.token);

const dashboard = await fetch(`${baseUrl}/api/admin-results`, {
  headers: { Authorization: `Bearer ${login.data.token}` },
});
assert.equal(dashboard.status, 200);
const data = await dashboard.json();
const record = data.records.find((item) => item.attemptId === attemptId);
assert.ok(record);
assert.equal(record.status, "completed");
assert.equal(record.score, 100);
assert.equal(record.percentage, 100);

console.log(
  JSON.stringify({
    attemptId,
    unauthorizedStatus: unauthorized.status,
    storedScore: record.score,
    storedPercentage: record.percentage,
    dashboardRecordCount: data.records.length,
  }),
);
