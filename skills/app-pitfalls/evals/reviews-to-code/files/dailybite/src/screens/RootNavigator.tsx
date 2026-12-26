import React from "react";
import { createNativeStackNavigator } from "@react-navigation/native-stack";
import { OrderListScreen } from "./OrderListScreen";
import { CheckoutScreen } from "../checkout/CheckoutScreen";
import { SettingsScreen } from "../settings/SettingsScreen";

const Stack = createNativeStackNavigator();

export function RootNavigator() {
  return (
    <Stack.Navigator>
      <Stack.Screen name="Orders" component={OrderListScreen} />
      <Stack.Screen name="Checkout" component={CheckoutScreen} />
      <Stack.Screen name="Settings" component={SettingsScreen} />
    </Stack.Navigator>
  );
}
