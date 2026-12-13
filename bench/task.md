Add coupon support to tinycart.

- An order can carry an optional coupon code, e.g. `"coupon": "SAVE10"` in the order JSON. Orders without a coupon must keep working exactly as before.
- Two coupons exist:
  - `SAVE10`: 10% off the subtotal, rounded down to whole yen.
  - `FLAT500`: 500 yen off the subtotal. The discount is never larger than the subtotal.
- Add `tinycart.pricing.discount(order) -> int`. It returns 0 when the order has no coupon and raises `ValueError("unknown coupon: <code>")` for any other code.
- Tax is charged on the subtotal after the discount, so `total(order)` is subtotal - discount + tax.
- The receipt gets one new line, `Discount (<code>): -<amount>`, between `Subtotal` and `Tax`, only when the order has a coupon.
- `--json` output gets a `"discount"` number for every order.
- `Order.to_dict()` includes `"coupon"` only when one is set.
