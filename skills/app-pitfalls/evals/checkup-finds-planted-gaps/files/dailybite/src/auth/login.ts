import { api } from "../api/client";
import { saveSession, Session } from "./session";

export async function logIn(email: string, password: string): Promise<Session> {
  try {
    const session = await api<Session>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    await saveSession(session);
    return session;
  } catch (error) {
    throw new Error("Wrong email or password.");
  }
}
