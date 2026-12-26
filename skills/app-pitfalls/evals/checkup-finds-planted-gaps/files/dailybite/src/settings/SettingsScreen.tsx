import React from "react";
import { Alert, Button, View } from "react-native";
import { api } from "../api/client";
import { logOut } from "../auth/logout";

export function SettingsScreen({ navigation }: any) {
  function confirmDelete() {
    Alert.alert("Delete account", "This removes your account and order history. It cannot be undone.", [
      { text: "Cancel", style: "cancel" },
      {
        text: "Delete",
        style: "destructive",
        onPress: async () => {
          await api("/account", { method: "DELETE" });
          await logOut();
          navigation.reset({ index: 0, routes: [{ name: "Orders" }] });
        },
      },
    ]);
  }

  return (
    <View style={{ padding: 24 }}>
      <Button title="Log out" onPress={logOut} />
      <Button title="Delete account" color="red" onPress={confirmDelete} />
    </View>
  );
}
