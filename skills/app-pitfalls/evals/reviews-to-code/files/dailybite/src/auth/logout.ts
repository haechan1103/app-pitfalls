import { clearSession } from "./session";

export async function logOut() {
  await clearSession();
}
