import io
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

from app.core.config import settings


class AdvertisementRenderer:
    WIDTH = 1080

    @staticmethod
    def _color(value: Any, default: str) -> tuple[int, int, int]:
        if not isinstance(value, str) or not value:
            value = default
        value = value.removeprefix("#")
        if len(value) != 6:
            raise ValueError("Brand colors must be six-digit hexadecimal values.")
        try:
            return tuple(int(value[index:index + 2], 16) for index in (0, 2, 4))
        except ValueError as error:
            raise ValueError("Brand colors must be six-digit hexadecimal values.") from error

    @staticmethod
    def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
        candidates = (
            Path("C:\\Windows\\Fonts\\arialbd.ttf" if bold else "C:\\Windows\\Fonts\\arial.ttf"),
        )
        for candidate in candidates:
            if candidate.is_file():
                return ImageFont.truetype(str(candidate), size=size)
        return ImageFont.load_default(size=size)

    @staticmethod
    def _background(width: int, height: int) -> Image.Image:
        top = (249, 247, 243)
        bottom = (231, 228, 221)
        image = Image.new("RGB", (width, height))
        draw = ImageDraw.Draw(image)
        for y in range(height):
            ratio = y / max(height - 1, 1)
            color = tuple(round(top[i] * (1 - ratio) + bottom[i] * ratio) for i in range(3))
            draw.line((0, y, width, y), fill=color)
        return image

    @staticmethod
    def _fit_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, width: int) -> str:
        words = text.split()
        lines: list[str] = []
        current = ""
        for word in words:
            candidate = f"{current} {word}".strip()
            if current and draw.textbbox((0, 0), candidate, font=font)[2] > width:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
        return "\n".join(lines[:2])

    def render(
        self,
        image_bytes: bytes,
        category: str,
        product_name: str,
        analysis: dict[str, Any],
        brand_identity: dict[str, Any],
    ) -> bytes:
        try:
            ratio_width, ratio_height = (
                int(part) for part in settings.DEFAULT_IMAGE_RATIO.split(":", maxsplit=1)
            )
        except (ValueError, AttributeError) as error:
            raise ValueError("DEFAULT_IMAGE_RATIO must be a width:height ratio.") from error
        if ratio_width <= 0 or ratio_height <= 0:
            raise ValueError("DEFAULT_IMAGE_RATIO dimensions must be positive.")

        width = self.WIDTH
        height = round(width * ratio_height / ratio_width)
        primary = self._color(brand_identity.get("primary_color"), "#202020")
        accent = self._color(brand_identity.get("accent_color"), "#A9825A")
        foreground = self._color(brand_identity.get("secondary_color"), "#FFFFFF")
        poster = self._background(width, height)
        draw = ImageDraw.Draw(poster)

        draw.ellipse((width - 300, 70, width + 60, 430), fill=(255, 255, 255))
        draw.ellipse((-170, height - 370, 210, height + 10), fill=(222, 216, 205))

        margin = 92
        draw.rounded_rectangle(
            (margin, 62, margin + 94, 70),
            radius=4,
            fill=accent,
        )
        draw.text(
            (margin, 96),
            "PRODUCT SPOTLIGHT",
            font=self._font(23, bold=True),
            fill=accent,
        )

        title = product_name.strip() or str(analysis.get("detected_product", "")).strip() or category
        title_font = self._font(54, bold=True)
        title_text = self._fit_text(draw, title, title_font, width - margin * 2)
        draw.multiline_text(
            (margin, 145),
            title_text,
            font=title_font,
            fill=primary,
            spacing=8,
        )

        card_top = 345
        card_bottom = height - 210
        card = Image.new("RGBA", (width - margin * 2, card_bottom - card_top), foreground + (255,))
        shadow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        shadow_draw = ImageDraw.Draw(shadow)
        shadow_draw.rounded_rectangle(
            (margin, card_top + 14, width - margin, card_bottom + 14),
            radius=30,
            fill=(28, 24, 19, 38),
        )
        poster = Image.alpha_composite(poster.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(18)))
        poster.alpha_composite(card, (margin, card_top))

        with Image.open(io.BytesIO(image_bytes)) as source:
            source = ImageOps.exif_transpose(source).convert("RGBA")
            source.thumbnail((width - margin * 2 - 60, card_bottom - card_top - 60), Image.Resampling.LANCZOS)
            x = (width - source.width) // 2
            y = card_top + (card.height - source.height) // 2
            poster.alpha_composite(source, (x, y))

        draw = ImageDraw.Draw(poster)
        footer_y = height - 150
        draw.rounded_rectangle(
            (margin, footer_y, margin + 14, footer_y + 62),
            radius=7,
            fill=accent,
        )
        draw.multiline_text(
            (margin + 32, footer_y),
            self._fit_text(draw, category, self._font(30, bold=True), width - margin * 2 - 32),
            font=self._font(30, bold=True),
            fill=primary,
        )
        draw.text(
            (margin + 32, footer_y + 44),
            "CURATED FOR YOUR STYLE",
            font=self._font(18),
            fill=accent,
        )

        output = io.BytesIO()
        poster.convert("RGB").save(output, format="PNG", optimize=True)
        return output.getvalue()
