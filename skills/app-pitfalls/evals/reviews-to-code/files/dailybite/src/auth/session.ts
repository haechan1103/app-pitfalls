import AsyncStorage from "@react-native-async-storage/async-storage";

export type Session = { userId: string; accessToken: string; refreshToken: string };
const KEY = "session.v2";

export async function getSession(): Promise<Session | null> {
  const raw = await AsyncStorage.getItem(KEY);
  return raw ? (JSON.parse(raw) as Session) : null;
}

export async function saveSession(session: Session) {
  await AsyncStorage.setItem(KEY, JSON.stringify(session));
}

export async function clearSession() {
  await AsyncStorage.removeItem(KEY);
}

export async function restoreSession() {
  return getSession();
}
