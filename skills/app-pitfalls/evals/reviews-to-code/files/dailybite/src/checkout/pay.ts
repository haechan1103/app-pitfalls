import { initPaymentSheet, presentPaymentSheet } from "@stripe/stripe-react-native";
import { api } from "../api/client";
import { applyCoupon, Coupon } from "./coupon";

export async function payForOrder(orderId: string, subtotal: number, coupon: Coupon | null) {
  const amount = applyCoupon(subtotal, coupon);
  const { clientSecret } = await api<{ clientSecret: string }>("/payments/intent", {
    method: "POST",
    body: JSON.stringify({ orderId, amount }),
  });
  await initPaymentSheet({ paymentIntentClientSecret: clientSecret, merchantDisplayName: "DailyBite" });
  const { error } = await presentPaymentSheet();
  if (error) throw new Error("Payment failed.");

  // Payment went through on the device: tell our backend the order is paid.
  await api(`/orders/${orderId}/mark-paid`, { method: "POST" });
}
