import React, { useState } from "react";
import { Alert, Button, Text, View } from "react-native";
import { payForOrder } from "./pay";
import { applyCoupon, Coupon } from "./coupon";

export function CheckoutScreen({ route, navigation }: any) {
  const { orderId, subtotal } = route.params;
  const [coupon] = useState<Coupon | null>(route.params.coupon ?? null);

  async function onPay() {
    try {
      await payForOrder(orderId, subtotal, coupon);
      navigation.replace("OrderConfirmed", { orderId });
    } catch (error: any) {
      Alert.alert("Error", error.message);
    }
  }

  return (
    <View style={{ padding: 24 }}>
      <Text>Total: {applyCoupon(subtotal, coupon)}</Text>
      <Button title="Pay" onPress={onPay} />
    </View>
  );
}
