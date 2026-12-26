import AsyncStorage from "@react-native-async-storage/async-storage";
import * as Notifications from "expo-notifications";
import { createClient } from "@supabase/supabase-js";

const supabase = createClient("https://dailybite.supabase.example", "public-anon-key");
const REGISTERED_KEY = "push.registered";

export async function registerPushOnce(userId: string) {
  if (await AsyncStorage.getItem(REGISTERED_KEY)) return;
  const { status } = await Notifications.requestPermissionsAsync();
  if (status !== "granted") return;
  const token = (await Notifications.getExpoPushTokenAsync()).data;
  await supabase.from("profiles").update({ push_token: token }).eq("id", userId);
  await AsyncStorage.setItem(REGISTERED_KEY, "1");
}
