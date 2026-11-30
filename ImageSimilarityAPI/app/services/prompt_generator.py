def merge_brand_identity(identity: dict | None) -> dict:
    if not identity:
        return {}
    allowed = {
        "primary_color",
        "secondary_color",
        "accent_color",
        "background_colors",
        "logo_url",
        "preferred_visual_style",
        "aspect_ratio",
        "other_brand_instructions",
    }
    return {key: value for key, value in identity.items() if key in allowed}
