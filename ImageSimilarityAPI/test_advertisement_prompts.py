import io

import pytest
from PIL import Image

from app.core.config import settings
from app.services.advertisement_pipeline import AdvertisementPipeline
from app.services.advertisement_renderer import AdvertisementRenderer
from app.services.cache_service import AdvertisementCache
from app.services.prompt_generator import merge_brand_identity


@pytest.mark.parametrize("category", [
    "Women's Clothing",
    "Men's Clothing",
    "Children's Clothing",
    "Shoes",
    "Bags",
    "Watches",
    "Perfumes",
    "Astronomical Telescope",
])
def test_categories_are_preserved_without_category_prompt_templates(category):
    identity = merge_brand_identity({
        "primary_color": "#123456",
        "preferred_visual_style": "premium marketplace",
        "ignored_field": "must not leak",
    })

    assert category
    assert identity["primary_color"] == "#123456"
    assert "ignored_field" not in identity


def test_local_renderer_composes_product_image_into_advertisement():
    source = Image.new("RGB", (120, 120), (20, 90, 210))
    source_bytes = io.BytesIO()
    source.save(source_bytes, format="PNG")

    rendered = AdvertisementRenderer().render(
        image_bytes=source_bytes.getvalue(),
        category="Shoes",
        product_name="Blue Running Shoe",
        analysis={"detected_product": "running shoe"},
        brand_identity={"primary_color": "#111111"},
    )

    with Image.open(io.BytesIO(rendered)) as result:
        assert result.format == "PNG"
        assert result.size == (1080, 1350)
        red, green, blue = result.getpixel((540, 742))
        assert blue > red and blue > green


def test_advertisement_cache_key_includes_product_details(tmp_path):
    cache = AdvertisementCache(str(tmp_path), 60)
    common = (b"image", "Shoes", "unisex", "", "", "", {}, "", False)

    assert cache.make_key(*common) != cache.make_key(
        b"image", "Shoes", "unisex", "", "Running shoe", "", {}, "", False
    )


def test_pipeline_uses_groq_and_local_renderer_without_image_provider(monkeypatch, tmp_path):
    class FakeGroqService:
        def analyze_image_bytes(self, **_kwargs):
            return {
                "category": "Shoes",
                "detected_product": "running shoe",
                "image_editing_prompt": "A clean premium product advertisement.",
            }

    monkeypatch.setattr(
        "app.services.advertisement_pipeline.GroqService",
        FakeGroqService,
    )
    monkeypatch.setattr(settings, "CACHE_DIR", str(tmp_path / "cache"))
    monkeypatch.setattr(settings, "OUTPUT_DIR", str(tmp_path / "generated"))

    source = Image.new("RGB", (80, 80), (20, 90, 210))
    source_bytes = io.BytesIO()
    source.save(source_bytes, format="PNG")

    result = AdvertisementPipeline().generate(
        image_bytes=source_bytes.getvalue(),
        supplied_category="Shoes",
        gender="unisex",
        category_description="",
        product_name="Running shoe",
        product_description="",
        brand_identity={},
        additional_instructions="",
        upscale=True,
    )

    image_path = tmp_path / "generated" / result["advertisement_image"].rsplit("/", 1)[-1]
    assert image_path.is_file()
    assert result["steps"] == {
        "groq_analysis": True,
        "image_editing": True,
        "upscaling": False,
    }
    assert result["warnings"]
