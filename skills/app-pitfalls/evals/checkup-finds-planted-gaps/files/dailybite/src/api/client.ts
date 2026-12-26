import { clearSession, getSession, saveSession } from "../auth/session";

const BASE_URL = "https://api.dailybite.example";

async function refreshToken(refresh: string) {
  const response = await fetch(`${BASE_URL}/auth/refresh`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh }),
  });
  if (!response.ok) throw new Error("refresh failed");
  return response.json();
}

export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const session = await getSession();
  const headers = {
    "Content-Type": "application/json",
    ...(session ? { Authorization: `Bearer ${session.accessToken}` } : {}),
    ...init.headers,
  };
  let response = await fetch(`${BASE_URL}${path}`, { ...init, headers });

  if (response.status === 401 && session) {
    try {
      const next = await refreshToken(session.refreshToken);
      await saveSession({ ...session, ...next });
      response = await fetch(`${BASE_URL}${path}`, {
        ...init,
        headers: { ...headers, Authorization: `Bearer ${next.accessToken}` },
      });
    } catch {
      await clearSession();
      throw new Error("SESSION_ENDED");
    }
  }
  if (!response.ok) throw new Error(`HTTP_${response.status}`);
  return response.json();
}
