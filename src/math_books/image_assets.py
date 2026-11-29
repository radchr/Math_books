"""Reusable image asset bank (assets/images/) with deterministic Pillow preprocessing for 9:16 dark scenes."""

from __future__ import annotations

import hashlib
import io
import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import httpx
from PIL import Image, ImageDraw, ImageEnhance, ImageOps

from math_books.media_io import atomic_json

IMAGE_PRESETS = ("portrait_circle", "portrait_card", "book_cutout", "sticker_clean", "raw")
IMAGE_TONES = ("original", "grayscale", "warm_mono", "invert_chalk")
IMAGE_CROPS = ("top", "center", "bottom")
_ID_RE = re.compile(r"^[a-z][a-z0-9_]*$")
_MAX_DOWNLOAD_BYTES = 25 * 1024 * 1024
_USER_AGENT = "MathBooksAssetBot/0.1 (https://github.com/; educational STEM video pipeline)"


def images_dir(root: Path) -> Path:
    return root / "assets" / "images"


def load_image_catalog(root: Path) -> dict[str, dict[str, Any]]:
    manifest_path = images_dir(root) / "manifest.json"
    if not manifest_path.is_file():
        return {}
    raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    items = raw.get("images") if isinstance(raw, dict) else None
    if not isinstance(items, list):
        raise ValueError("Image catalog must contain an 'images' list")
    catalog: dict[str, dict[str, Any]] = {}
    for entry in items:
        if not isinstance(entry, dict):
            raise ValueError("Image catalog entry must be an object")
        iid = entry.get("id")
        if not isinstance(iid, str) or not iid.strip() or iid in catalog:
            raise ValueError(f"Invalid or duplicate image asset id: {iid!r}")
        for field in ("file", "title", "license", "author", "sha256"):
            if not isinstance(entry.get(field), str) or not entry[field].strip():
                raise ValueError(f"Image asset {iid!r} missing required field {field!r}")
        catalog[iid] = entry
    return catalog


def query_image_catalog(
    root: Path,
    *,
    preset: str | None = None,
    tag: str | None = None,
) -> list[dict[str, Any]]:
    catalog = load_image_catalog(root)
    results: list[dict[str, Any]] = []
    for iid in sorted(catalog):
        item = catalog[iid]
        if preset is not None and item.get("preset") != preset:
            continue
        if tag is not None and tag not in item.get("tags", []):
            continue
        results.append(item)
    return results


def resolve_image_asset(root: Path, asset_id: str) -> tuple[Path, dict[str, Any]]:
    """Validate image asset provenance (file exists, inside assets/images, matching SHA-256)."""
    catalog = load_image_catalog(root)
    if asset_id not in catalog:
        available = ", ".join(sorted(catalog)) or "(none)"
        raise ValueError(f"Unknown image asset {asset_id!r}. Available: {available}")
    entry = catalog[asset_id]
    base = images_dir(root).resolve()
    asset_path = (base / entry["file"]).resolve()
    if not asset_path.is_relative_to(base) or not asset_path.is_file():
        raise FileNotFoundError(f"Image asset file missing or escapes assets/images: {entry['file']}")
    actual_sha = hashlib.sha256(asset_path.read_bytes()).hexdigest()
    if actual_sha != entry["sha256"]:
        raise ValueError(f"Image asset checksum mismatch for {asset_id!r}")
    return asset_path, entry


def _crop_to_aspect(img: Image.Image, target_ratio: float, crop: str) -> Image.Image:
    width, height = img.size
    current_ratio = width / height
    if abs(current_ratio - target_ratio) < 1e-4:
        return img
    if current_ratio > target_ratio:
        new_w = max(1, round(height * target_ratio))
        left = (width - new_w) // 2
        return img.crop((left, 0, left + new_w, height))
    new_h = max(1, round(width / target_ratio))
    if crop == "top":
        # Bias slightly below the very top edge so portraits keep headroom and center eyes cleanly.
        top = min(height - new_h, round((height - new_h) * 0.14))
    elif crop == "bottom":
        top = height - new_h
    else:
        top = (height - new_h) // 2
    return img.crop((0, top, width, top + new_h))


def _apply_tone(img: Image.Image, tone: str) -> Image.Image:
    if tone not in IMAGE_TONES:
        raise ValueError(f"Unknown tone {tone!r}; choose one of {IMAGE_TONES}")
    rgba = img.convert("RGBA")
    if tone == "original":
        return rgba
    alpha = rgba.getchannel("A")
    gray = ImageOps.autocontrast(rgba.convert("L"), cutoff=1)
    if tone == "grayscale":
        rgb = Image.merge("RGB", (gray, gray, gray))
        return Image.merge("RGBA", (*rgb.split(), alpha))
    if tone == "warm_mono":
        # Archival warm-ivory highlights over deep slate shadows — high legibility on dark 9:16 backgrounds.
        colored = ImageOps.colorize(gray, black="#181E2B", mid="#9B856A", white="#F5E6CC")
        return Image.merge("RGBA", (*colored.split(), alpha))
    # invert_chalk: dark ink on white paper -> light chalk on transparent background.
    inv = ImageOps.invert(gray)
    inv = ImageOps.autocontrast(inv, cutoff=2)
    chalk_alpha = inv.point(lambda p: 0 if p < 28 else min(255, int(p * 1.15)))
    combined_alpha = Image.composite(chalk_alpha, Image.new("L", img.size, 0), alpha)
    chalk_rgb = Image.new("RGB", img.size, (241, 245, 249))
    return Image.merge("RGBA", (*chalk_rgb.split(), combined_alpha))


def _apply_circle_mask(img: Image.Image) -> Image.Image:
    size = img.size
    scale = 4
    mask_hi = Image.new("L", (size[0] * scale, size[1] * scale), 0)
    draw = ImageDraw.Draw(mask_hi)
    pad = scale * 2
    draw.ellipse((pad, pad, size[0] * scale - pad, size[1] * scale - pad), fill=255)
    mask = mask_hi.resize(size, Image.Resampling.LANCZOS)
    rgba = img.convert("RGBA")
    existing_alpha = rgba.getchannel("A")
    final_alpha = Image.composite(existing_alpha, Image.new("L", size, 0), mask)
    rgba.putalpha(final_alpha)
    return rgba


def _apply_rounded_mask(img: Image.Image, radius_fraction: float = 0.08) -> Image.Image:
    size = img.size
    scale = 4
    mask_hi = Image.new("L", (size[0] * scale, size[1] * scale), 0)
    draw = ImageDraw.Draw(mask_hi)
    radius = max(4, round(min(size) * radius_fraction * scale))
    draw.rounded_rectangle((0, 0, size[0] * scale - 1, size[1] * scale - 1), radius=radius, fill=255)
    mask = mask_hi.resize(size, Image.Resampling.LANCZOS)
    rgba = img.convert("RGBA")
    existing_alpha = rgba.getchannel("A")
    final_alpha = Image.composite(existing_alpha, Image.new("L", size, 0), mask)
    rgba.putalpha(final_alpha)
    return rgba


def _trim_transparent(img: Image.Image, pad_px: int = 8) -> Image.Image:
    rgba = img.convert("RGBA")
    bbox = rgba.getchannel("A").getbbox()
    if bbox is None:
        return rgba
    x0 = max(0, bbox[0] - pad_px)
    y0 = max(0, bbox[1] - pad_px)
    x1 = min(rgba.width, bbox[2] + pad_px)
    y1 = min(rgba.height, bbox[3] + pad_px)
    return rgba.crop((x0, y0, x1, y1))


def process_image(
    src: Image.Image,
    *,
    preset: str = "portrait_circle",
    tone: str = "original",
    crop: str = "top",
    max_size: int = 960,
) -> Image.Image:
    """Deterministically transform a source image into a clean RGBA PNG ready for 9:16 dark Manim scenes."""
    if preset not in IMAGE_PRESETS:
        raise ValueError(f"Unknown image preset {preset!r}; choose one of {IMAGE_PRESETS}")
    if tone not in IMAGE_TONES:
        raise ValueError(f"Unknown image tone {tone!r}; choose one of {IMAGE_TONES}")
    if crop not in IMAGE_CROPS:
        raise ValueError(f"Unknown crop {crop!r}; choose one of {IMAGE_CROPS}")
    if max_size < 64 or max_size > 2048:
        raise ValueError(f"max_size must be in [64, 2048], got {max_size}")

    img = ImageOps.exif_transpose(src).convert("RGBA")

    if preset == "portrait_circle":
        img = _crop_to_aspect(img, 1.0, crop)
        side = min(max_size, max(img.width, img.height))
        img = img.resize((side, side), Image.Resampling.LANCZOS)
        img = _apply_tone(img, tone)
        if tone == "original":
            rgb = ImageEnhance.Contrast(img.convert("RGB")).enhance(1.06)
            img = Image.merge("RGBA", (*rgb.split(), img.getchannel("A")))
        return _apply_circle_mask(img)

    if preset == "portrait_card":
        img = _crop_to_aspect(img, 4 / 5, crop)
        target_h = min(max_size, img.height)
        target_w = max(1, round(target_h * 4 / 5))
        img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
        img = _apply_tone(img, tone)
        return _apply_rounded_mask(img, radius_fraction=0.08)

    if preset == "book_cutout":
        img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
        effective_tone = "invert_chalk" if tone == "original" else tone
        return _apply_tone(img, effective_tone)

    if preset == "sticker_clean":
        img = _trim_transparent(img, pad_px=8)
        img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
        return _apply_tone(img, tone)

    # raw
    img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
    return _apply_tone(img, tone)


def download_image_bytes(url: str, *, max_bytes: int = _MAX_DOWNLOAD_BYTES) -> bytes:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError(f"Unsupported image URL: {url!r}")
    with httpx.Client(follow_redirects=True, timeout=30.0, headers={"User-Agent": _USER_AGENT}) as client:
        with client.stream("GET", url) as response:
            response.raise_for_status()
            chunks: list[bytes] = []
            total = 0
            for chunk in response.iter_bytes():
                total += len(chunk)
                if total > max_bytes:
                    raise ValueError(f"Image download exceeds {max_bytes} bytes limit")
                chunks.append(chunk)
    return b"".join(chunks)


def _save_catalog_entry(root: Path, entry: dict[str, Any], *, overwrite: bool) -> dict[str, Any]:
    out_dir = images_dir(root)
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = out_dir / "manifest.json"
    existing = load_image_catalog(root)
    iid = entry["id"]
    if iid in existing and not overwrite:
        raise ValueError(f"Image asset {iid!r} already exists in manifest.json; pass --overwrite to replace")
    existing[iid] = entry
    ordered = [existing[key] for key in sorted(existing)]
    atomic_json(manifest_path, {"version": 1, "images": ordered})
    return entry


def import_image_asset(
    root: Path,
    *,
    image_id: str,
    title: str,
    license_str: str,
    author: str,
    source_path: Path | None = None,
    source_url: str | None = None,
    preset: str = "portrait_circle",
    tone: str = "original",
    crop: str = "top",
    max_size: int = 960,
    tags: list[str] | None = None,
    overwrite: bool = False,
) -> dict[str, Any]:
    """Import a local or remote image, process it with Pillow, and register it in assets/images/manifest.json."""
    if not _ID_RE.fullmatch(image_id):
        raise ValueError(f"Invalid image id {image_id!r}; use lowercase letters, digits, underscores")
    if (source_path is None) == (source_url is None):
        raise ValueError("Provide exactly one of source_path or source_url")

    out_dir = images_dir(root)
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"{image_id}.png"
    if target.exists() and not overwrite:
        raise FileExistsError(f"Image asset already exists: {target}; pass --overwrite to replace")

    if source_url is not None:
        raw_bytes = download_image_bytes(source_url)
        with Image.open(io.BytesIO(raw_bytes)) as opened:
            processed = process_image(opened, preset=preset, tone=tone, crop=crop, max_size=max_size)
        source_kind = "url"
    else:
        assert source_path is not None
        if not source_path.is_file():
            raise FileNotFoundError(f"Source image file not found: {source_path}")
        with Image.open(source_path) as opened:
            processed = process_image(opened, preset=preset, tone=tone, crop=crop, max_size=max_size)
        source_kind = "local"

    fd, tmp_name = tempfile.mkstemp(dir=out_dir, prefix=f".{image_id}.", suffix=".png")
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        processed.save(tmp_path, format="PNG", optimize=True)
        tmp_path.replace(target)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise

    sha256 = hashlib.sha256(target.read_bytes()).hexdigest()
    entry: dict[str, Any] = {
        "id": image_id,
        "file": target.name,
        "asset_path": f"assets/images/{target.name}",
        "title": title,
        "source": source_kind,
        "license": license_str,
        "author": author,
        "preset": preset,
        "tone": tone,
        "crop": crop,
        "width": processed.width,
        "height": processed.height,
        "sha256": sha256,
        "tags": sorted(set(tags or [])),
    }
    if source_url is not None:
        entry["source_url"] = source_url
    return _save_catalog_entry(root, entry, overwrite=overwrite)
