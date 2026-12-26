import { api } from "../api/client";
import { saveSession, Session } from "./session";

export function normalizeEmail(email: string) {
  return email.trim().toLowerCase();
}

export async function signUp(email: string, password: string, name: string) {
  const session = await api<Session>("/auth/signup", {
    method: "POST",
    body: JSON.stringify({ email: normalizeEmail(email), password, name: name.trim() }),
  });
  await saveSession(session);
  return session;
}
