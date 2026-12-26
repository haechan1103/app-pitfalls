import * as Application from "expo-application";

const VERSION_URL = "https://api.dailybite.example/min-version";

export async function checkVersionGate(): Promise<{ blocked: boolean }> {
  try {
    const response = await fetch(VERSION_URL);
    const { minimum } = await response.json();
    const current = Application.nativeApplicationVersion ?? "0";
    return { blocked: current < minimum };
  } catch {
    return { blocked: true };
  }
}
