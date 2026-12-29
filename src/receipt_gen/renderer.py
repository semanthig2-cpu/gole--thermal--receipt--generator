
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .gole_bridge import to_gole, GoleBridgeError
from .measurement import measure_image


DPI = 203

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


def wrap_text(draw, text, selected_font, max_width):
    """Wrap text according to its actual rendered pixel width."""
    words = str(text).split()
    if not words:
        return [""]

    result = []
    current = ""

    for word in words:
        candidate = f"{current} {word}".strip()

        if draw.textlength(candidate, font=selected_font) <= max_width:
            current = candidate
            continue

        if current:
            result.append(current)

        # Split a single long word when necessary.
        current = ""
        for character in word:
            candidate = current + character

            if (
                current
                and draw.textlength(candidate, font=selected_font)
                > max_width
            ):
                result.append(current)
                current = character
            else:
                current = candidate

    if current:
        result.append(current)

    return result


def render(data, calc, width, mode, path, compact=False):

    if width not in DOT_WIDTHS:
        raise ValueError("Invalid receipt width")

    if mode not in ("decimal", "gole"):
        raise ValueError("Invalid receipt mode")

    px = DOT_WIDTHS[width]
    margin = 12
    size = 16 if compact else 18
    gap = 4 if compact else 6
    line_height = size + gap

    normal_font = font(size)
    gole_font = font(size, True)

    max_width = px - (2 * margin)

    # Each entry contains one or more text parts.
    lines = []

    def add(text, kind="normal"):
        lines.append([(str(text), kind)])

    def add_wrapped(text, selected_font, kind="normal"):
        for part in wrap_text(
            ImageDraw.Draw(Image.new("RGB", (1, 1))),
            text,
            selected_font,
            max_width,
        ):
            add(part, kind)

    # Store information
    add_wrapped(data["store"]["name"], normal_font, "center")
    add_wrapped(data["store"].get("address", ""), normal_font, "center")

    add_wrapped(
        "GSTIN: " + data["store"].get("gstin", "N/A"),
        normal_font,
    )
    add_wrapped(
        "Invoice: " + data.get("invoice_no", "N/A"),
        normal_font,
    )
    add_wrapped(
        "Date: " + data.get("date", "N/A"),
        normal_font,
    )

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

            # Keep the Gole values together when possible.
            mixed_parts = [
                ("Qty: ", "normal"),
                (qty, "gole"),
                ("  Rate: ", "normal"),
                (rate, "gole"),
            ]

            lines.append(mixed_parts)

        else:
            add_wrapped(
                f"Qty: {qty}  Rate: {rate}",
                normal_font,
            )

        add_wrapped(item["name"], normal_font)
        add_wrapped(
            f'Amount: {item["line_total"]:.2f}',
            normal_font,
        )

    # Bill totals
    add("-" * 34)
    add_wrapped(f'Subtotal: {calc["subtotal"]:.2f}', normal_font)
    add_wrapped(f'CGST: {calc["cgst"]:.2f}', normal_font)
    add_wrapped(f'SGST: {calc["sgst"]:.2f}', normal_font)
    add_wrapped(f'TOTAL: {calc["grand_total"]:.2f}', normal_font)
    add("Thank you!", "center")

    # Render all lines first to calculate actual image height.
    temp = Image.new("RGB", (px, 1), "white")
    temp_draw = ImageDraw.Draw(temp)

    rendered_lines = []

    for parts in lines:
        if len(parts) == 1:
            text, kind = parts[0]
            selected_font = normal_font

            wrapped = wrap_text(
                temp_draw,
                text,
                selected_font,
                max_width,
            )

            for part in wrapped:
                rendered_lines.append([(part, kind)])
        else:
            rendered_lines.append(parts)

    height = margin * 2 + len(rendered_lines) * line_height

    im = Image.new("RGB", (px, height), "white")
    draw = ImageDraw.Draw(im)

    y = margin

    for parts in rendered_lines:

        if len(parts) == 1:
            text, kind = parts[0]
            selected_font = normal_font

            if kind == "center":
                text_width = draw.textlength(
                    text,
                    font=selected_font,
                )
                x = max(
                    margin,
                    (px - text_width) // 2,
                )
            else:
                x = margin

            draw.text(
                (x, y),
                text,
                fill="black",
                font=selected_font,
            )

        else:
            x = margin

            for part, part_kind in parts:
                selected_font = (
                    gole_font if part_kind == "gole"
                    else normal_font
                )

                part_width = draw.textlength(
                    part,
                    font=selected_font,
                )

                if x + part_width > px - margin:
                    y += line_height
                    x = margin

                draw.text(
                    (x, y),
                    part,
                    fill="black",
                    font=selected_font,
                )

                x += part_width

        y += line_height

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    im.save(path, dpi=(DPI, DPI))

    return measure_image(path, DPI)
