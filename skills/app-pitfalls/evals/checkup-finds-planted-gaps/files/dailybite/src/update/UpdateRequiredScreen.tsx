import React from "react";
import { Button, Linking, Text, View } from "react-native";

export function UpdateRequiredScreen() {
  return (
    <View style={{ flex: 1, justifyContent: "center", padding: 24 }}>
      <Text>Please update DailyBite to continue.</Text>
      <Button title="Update" onPress={() => Linking.openURL("https://apps.apple.com/app/id0000000000")} />
    </View>
  );
}
