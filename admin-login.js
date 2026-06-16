import {
  createAdminToken,
  passwordIsValid,
} from "../lib/admin-auth.js";

export default async function handler(request, response) {
  response.setHeader("Cache-Control", "no-store");
  if (request.method !== "POST") {
    response.setHeader("Allow", "POST");
    return response.status(405).json({ error: "Method not allowed." });
  }

  if (!passwordIsValid(request.body?.password)) {
    await new Promise((resolve) => setTimeout(resolve, 350));
    return response.status(401).json({ error: "Incorrect password." });
  }

  return response.status(200).json({ token: createAdminToken() });
}
