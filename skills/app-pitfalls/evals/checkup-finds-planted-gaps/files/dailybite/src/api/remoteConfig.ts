const CONFIG_URL = "https://api.dailybite.example/config";

export type RemoteConfig = { maintenance: boolean; orderCutoff: string };

export async function loadRemoteConfig(): Promise<RemoteConfig> {
  const response = await fetch(CONFIG_URL);
  const body = await response.json();
  return { maintenance: body.maintenance, orderCutoff: body.order_cutoff };
}
