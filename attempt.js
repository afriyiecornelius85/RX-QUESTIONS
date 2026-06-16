import { get, put } from "@vercel/blob";
import { randomUUID } from "node:crypto";
import {
  calculateScore,
  courseForId,
  sanitizeAnswers,
} from "../lib/score.js";

const UUID_PATTERN =
  /^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;

function text(value, maximum) {
  return typeof value === "string" ? value.trim().slice(0, maximum) : "";
}

function integer(value, minimum, maximum) {
  const number = Number.parseInt(value, 10);
  return Number.isFinite(number)
    ? Math.max(minimum, Math.min(maximum, number))
    : minimum;
}

function validDate(value, fallback) {
  const timestamp = Date.parse(value);
  return Number.isFinite(timestamp) ? new Date(timestamp).toISOString() : fallback;
}

async function writeAttempt(record) {
  await put(
    `attempts/${record.attemptId}.json`,
    JSON.stringify(record),
    {
      access: "private",
      allowOverwrite: true,
      contentType: "application/json",
      cacheControlMaxAge: 60,
    },
  );
}

async function completedAttemptExists(attemptId) {
  const existing = await get(`attempts/${attemptId}.json`, {
    access: "private",
    useCache: false,
  });
  if (!existing || existing.statusCode !== 200) {
    return false;
  }
  const record = await new Response(existing.stream).json();
  return record.status === "completed";
}

export default async function handler(request, response) {
  response.setHeader("Cache-Control", "no-store");
  if (request.method !== "POST") {
    response.setHeader("Allow", "POST");
    return response.status(405).json({ error: "Method not allowed." });
  }

  const body = request.body || {};
  const action = text(body.action, 20);
  const candidate = text(body.candidate, 80);
  const course = courseForId(text(body.courseId, 80) || "pharmacovigilance-pharmacoepidemiology");
  const suppliedAttemptId = text(body.attemptId, 50);
  const attemptId = UUID_PATTERN.test(suppliedAttemptId)
    ? suppliedAttemptId
    : randomUUID();

  if (!candidate) {
    return response.status(400).json({ error: "Candidate name is required." });
  }
  if (!course) {
    return response.status(400).json({ error: "Unknown course." });
  }
  if (!["start", "progress", "complete"].includes(action)) {
    return response.status(400).json({ error: "Unknown attempt action." });
  }

  const now = new Date().toISOString();
  const startedAt = validDate(body.startedAt, now);
  const baseRecord = {
    version: 1,
    attemptId,
    candidate,
    courseId: course.id,
    courseName: course.title,
    totalQuestions: course.questions.length,
    startedAt,
    updatedAt: now,
  };

  if (action === "complete") {
    const answers = sanitizeAnswers(course, body.answers);
    const result = calculateScore(course, answers);
    const completedAt = now;
    const durationSeconds = Math.max(
      0,
      Math.round((Date.parse(completedAt) - Date.parse(startedAt)) / 1000),
    );
    const record = {
      ...baseRecord,
      status: "completed",
      answered: Object.keys(answers).length,
      currentQuestion: course.questions.length,
      completedAt,
      durationSeconds,
      ...result,
    };
    await writeAttempt(record);
    return response.status(200).json({
      ok: true,
      attemptId,
      score: result.score,
      percentage: result.percentage,
    });
  }

  if (action === "progress" && (await completedAttemptExists(attemptId))) {
    return response.status(200).json({ ok: true, attemptId, completed: true });
  }

  const record = {
    ...baseRecord,
    status: "in_progress",
    answered: integer(body.answered, 0, course.questions.length),
    currentQuestion: integer(body.currentQuestion, 1, course.questions.length),
  };
  await writeAttempt(record);
  return response.status(200).json({ ok: true, attemptId });
}
