import { get, list } from "@vercel/blob";
import {
  adminTokenIsValid,
  bearerToken,
} from "../lib/admin-auth.js";

async function readRecord(pathname) {
  const result = await get(pathname, {
    access: "private",
    useCache: false,
  });
  if (!result || result.statusCode !== 200) {
    return null;
  }
  return new Response(result.stream).json();
}

async function allAttemptBlobs() {
  const blobs = [];
  let cursor;
  do {
    const page = await list({
      prefix: "attempts/",
      limit: 1000,
      cursor,
    });
    blobs.push(...page.blobs);
    cursor = page.hasMore ? page.cursor : undefined;
  } while (cursor);
  return blobs;
}

export default async function handler(request, response) {
  response.setHeader("Cache-Control", "no-store");
  if (request.method !== "GET") {
    response.setHeader("Allow", "GET");
    return response.status(405).json({ error: "Method not allowed." });
  }
  if (!adminTokenIsValid(bearerToken(request))) {
    return response.status(401).json({ error: "Administrator login required." });
  }

  const blobs = await allAttemptBlobs();
  const records = (
    await Promise.all(blobs.map((blob) => readRecord(blob.pathname)))
  )
    .filter(Boolean)
    .sort((left, right) => Date.parse(right.updatedAt) - Date.parse(left.updatedAt));

  const completed = records.filter((record) => record.status === "completed");
  const activeThreshold = Date.now() - 10 * 60 * 1000;
  const active = records.filter(
    (record) =>
      record.status === "in_progress" &&
      Date.parse(record.updatedAt) >= activeThreshold,
  );
  const average = completed.length
    ? Math.round(
        completed.reduce((total, record) => total + record.percentage, 0) /
          completed.length,
      )
    : 0;
  const highest = completed.length
    ? Math.max(...completed.map((record) => record.percentage))
    : 0;

  return response.status(200).json({
    generatedAt: new Date().toISOString(),
    summary: {
      active: active.length,
      completed: completed.length,
      average,
      highest,
    },
    records,
  });
}
