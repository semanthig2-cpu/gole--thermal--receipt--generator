
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .gole_bridge import to_gole, GoleBridgeError
from .measurement import measure_image


DPI = 203

# Assumed printable dot widths.
DOT_WIDTHS = {
    "58mm": 384,
    "80mm": 576,
}


def font(size, gole=False):
    root = Path(__file__).resolve().parents[2]
    font_path = root / "assets" / "GoleStandard_PUA.ttf"

    if gole:
        if not font_path.exists():
            raise FileNotFoundError(
                f"Gole font not found: {font_path}"
            )
        return ImageFont.truetype(str(font_path), size)

    try:
        return ImageFont.truetype("DejaVuSansMono.ttf", size)
    except OSError:
        return ImageFont.load_default()


def render(data, calc, width, mode, path, compact=False):

    if width not in DOT_WIDTHS:
        raise ValueError("Invalid receipt width")

    if mode not in ("decimal", "gole"):
        raise ValueError("Invalid receipt mode")

    px = DOT_WIDTHS[width]

    margin = 12
    size = 16 if compact else 18
    gap = 4 if compact else 6

    normal_font = font(size)
    gole_font = font(size, True)

    lines = []

    def add(text, kind="normal"):
        lines.append((str(text), kind))

    # Store information
    add(data["store"]["name"], "center")
    add(data["store"].get("address", ""), "center")

    add("GSTIN: " + data["store"].get("gstin", "N/A"))
    add("Invoice: " + data.get("invoice_no", "N/A"))
    add("Date: " + data.get("date", "N/A"))

    add("-" * 34)
    add("ITEM / QTY / RATE")
    add("-" * 34)

    # Item details
    for item in calc["items"]:

        qty = str(item["qty_decimal"])
        rate = f'{item["rate_decimal"]:.2f}'

        if mode == "gole":

            try:
                qty = to_gole(qty)["pua"]
                rate = to_gole(rate)["pua"]

            except GoleBridgeError as e:
                raise RuntimeError(
                    "Gole conversion failed. Check Node.js installation."
                ) from e

            # Keep labels and Gole symbols on one horizontal line.
            mixed_line = [
                ("Qty: ", "normal"),
                (qty, "gole"),
                ("  Rate: ", "normal"),
                (rate, "gole"),
            ]

            lines.append((mixed_line, "mixed"))

        else:
            add(f"Qty: {qty}  Rate: {rate}")

        add(item["name"][:22])
        add(f'Amount: {item["line_total"]:.2f}')

    # Bill totals
    add("-" * 34)
    add(f'Subtotal: {calc["subtotal"]:.2f}')
    add(f'CGST: {calc["cgst"]:.2f}')
    add(f'SGST: {calc["sgst"]:.2f}')
    add(f'TOTAL: {calc["grand_total"]:.2f}')

    add("Thank you!", "center")

    # Calculate receipt image height
    height = margin * 2 + len(lines) * (size + gap)

    im = Image.new("RGB", (px, height), "white")
    draw = ImageDraw.Draw(im)

    y = margin

    # Draw receipt lines
    for text, kind in lines:

        x = margin

        if kind == "mixed":

            for part, part_kind in text:

                current_font = (
                    gole_font if part_kind == "gole"
                    else normal_font
                )

                draw.text(
                    (x, y),
                    part,
                    fill="black",
                    font=current_font
                )

                x += draw.textlength(
                    part,
                    font=current_font
                )

        else:

            current_font = normal_font

            if kind == "center":
                bbox = draw.textbbox(
                    (0, 0),
                    text,
                    font=normal_font
                )

                text_width = bbox[2] - bbox[0]

                x = max(
                    margin,
                    (px - text_width) // 2
                )

            draw.text(
                (x, y),
                text,
                fill="black",
                font=current_font
            )

        y += size + gap

    # Save receipt image
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    im.save(path, dpi=(DPI, DPI))

    # Return measured receipt dimensions
    return measure_image(path, DPI)
