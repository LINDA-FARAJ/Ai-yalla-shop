import hashlib
import json
import shutil
import time
from pathlib import Path


class AdvertisementCache:
    def __init__(self, directory: str, expiration_seconds: int):
        self.directory = Path(directory)
        self.expiration_seconds = expiration_seconds
        self.directory.mkdir(parents=True, exist_ok=True)

    def make_key(
        self,
        image_bytes: bytes,
        category: str,
        gender: str,
        category_description: str,
        product_name: str,
        product_description: str,
        brand_identity: dict,
        additional_instructions: str,
        upscale: bool,
    ) -> str:
        normalized_identity = json.dumps(
            brand_identity, sort_keys=True, ensure_ascii=False, separators=(",", ":")
        )
        payload = "\n".join([
            hashlib.sha256(image_bytes).hexdigest(),
            category.strip(),
            gender.strip(),
            category_description.strip(),
            product_name.strip(),
            product_description.strip(),
            normalized_identity,
            additional_instructions.strip(),
            str(upscale),
        ])
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def get(self, key: str) -> dict | None:
        entry = self.directory / key
        if not entry.is_dir():
            return None
        if time.time() - entry.stat().st_mtime > self.expiration_seconds:
            shutil.rmtree(entry)
            return None
        try:
            data = json.loads((entry / "result.json").read_text("utf-8"))
            image_path = entry / "advertisement.png"
            if not image_path.is_file():
                return None
            data["cached_image_path"] = str(image_path)
            return data
        except (OSError, json.JSONDecodeError):
            return None

    def put(self, key: str, image_bytes: bytes, result: dict) -> None:
        entry = self.directory / key
        entry.mkdir(parents=True, exist_ok=True)
        (entry / "advertisement.png").write_bytes(image_bytes)
        (entry / "result.json").write_text(
            json.dumps(result, ensure_ascii=False),
            encoding="utf-8",
        )
