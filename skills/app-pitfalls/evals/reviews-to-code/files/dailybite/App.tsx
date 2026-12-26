import React, { useEffect, useState } from "react";
import { ActivityIndicator, View } from "react-native";
import { NavigationContainer } from "@react-navigation/native";
import { checkVersionGate } from "./src/update/versionGate";
import { loadRemoteConfig } from "./src/api/remoteConfig";
import { restoreSession } from "./src/auth/session";
import { registerPushOnce } from "./src/notifications/register";
import { RootNavigator } from "./src/screens/RootNavigator";
import { UpdateRequiredScreen } from "./src/update/UpdateRequiredScreen";

export default function App() {
  const [ready, setReady] = useState(false);
  const [blocked, setBlocked] = useState(false);

  useEffect(() => {
    (async () => {
      const gate = await checkVersionGate();
      const config = await loadRemoteConfig();
      const session = await restoreSession();
      if (session) await registerPushOnce(session.userId);
      setBlocked(gate.blocked || config.maintenance);
      setReady(true);
    })();
  }, []);

  if (!ready) {
    return (
      <View style={{ flex: 1, justifyContent: "center" }}>
        <ActivityIndicator />
      </View>
    );
  }
  if (blocked) return <UpdateRequiredScreen />;
  return (
    <NavigationContainer>
      <RootNavigator />
    </NavigationContainer>
  );
}
