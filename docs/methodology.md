# Methodology
Use fictional bills only. Calculate money with `Decimal` and `ROUND_HALF_UP` to two decimal places. Convert only item quantity and rate using the official Gole npm package. Render decimal and Gole receipts at the same target dot width and layout settings. Measure image height and calculate `height_px / 203 * 25.4`. Savings are `(decimal_mm - gole_mm) / decimal_mm * 100`.

The configured 384 and 576 dot widths are assumptions, not verified printer specifications. This is a software rendering experiment, not a physical-printer test.
