export type Coupon = { code: string; percentOff: number; expiresAt: string; minimum: number };

export function applyCoupon(subtotal: number, coupon: Coupon | null) {
  if (!coupon) return subtotal;
  if (new Date(coupon.expiresAt) < new Date()) return subtotal;
  if (subtotal < coupon.minimum) return subtotal;
  return Math.round(subtotal * (1 - coupon.percentOff / 100));
}
