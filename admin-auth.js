import {
  createHash,
  createHmac,
  timingSafeEqual,
} from "node:crypto";

const TOKEN_LIFETIME_SECONDS = 12 * 60 * 60;

function safeEqual(left, right) {
  const leftBuffer = Buffer.from(left);
  const rightBuffer = Buffer.from(right);
  return (
    leftBuffer.length === rightBuffer.length &&
    timingSafeEqual(leftBuffer, rightBuffer)
  );
}

function sessionSecret() {
  const secret = process.env.ADMIN_SESSION_SECRET;
  if (!secret) {
    throw new Error("ADMIN_SESSION_SECRET is not configured.");
  }
  return secret;
}

function sign(payload) {
  return createHmac("sha256", sessionSecret())
    .update(payload)
    .digest("base64url");
}

export function passwordIsValid(password) {
  const expectedHash = process.env.ADMIN_PASSWORD_HASH;
  if (!expectedHash || typeof password !== "string") {
    return false;
  }
  const actualHash = createHash("sha256").update(password).digest("hex");
  return safeEqual(actualHash, expectedHash);
}

export function createAdminToken() {
  const payload = Buffer.from(
    JSON.stringify({
      role: "admin",
      exp: Math.floor(Date.now() / 1000) + TOKEN_LIFETIME_SECONDS,
    }),
  ).toString("base64url");
  return `${payload}.${sign(payload)}`;
}

export function adminTokenIsValid(token) {
  if (typeof token !== "string") {
    return false;
  }
  const [payload, signature] = token.split(".");
  if (!payload || !signature || !safeEqual(sign(payload), signature)) {
    return false;
  }
  try {
    const decoded = JSON.parse(
      Buffer.from(payload, "base64url").toString("utf8"),
    );
    return (
      decoded.role === "admin" &&
      Number.isFinite(decoded.exp) &&
      decoded.exp > Math.floor(Date.now() / 1000)
    );
  } catch {
    return false;
  }
}

export function bearerToken(request) {
  const header = request.headers.authorization || "";
  return header.startsWith("Bearer ") ? header.slice(7) : "";
}
