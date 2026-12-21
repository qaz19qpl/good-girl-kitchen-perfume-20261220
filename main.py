#!/usr/bin/env python3
"""Write the Good Girl-inspired kitchen perfume recipe to /output/entry.txt.

The recipe text itself is the deliverable and is kept verbatim in ``ENTRY``.
Around it, this module adds the checks a careful maker would want before
trusting the file: the ingredient weights must sum to the stated 50 g batch,
every weighed ingredient must actually appear in the recipe text, and the
file is written atomically and read back to prove what landed on disk is
exactly the intended text.
"""

from __future__ import annotations

import hashlib
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path

ENTRY = """Good Girl-inspired kitchen perfume (not the original formula), 50 g
Use cosmetic-grade fragrance oils/absolutes; if a supplier's skin-safe maximum is lower, use that amount and top up with alcohol.
Almond 0.6 g; coffee 1.0 g; tuberose 1.3 g; jasmine sambac 1.1 g; tonka bean 0.5 g; cacao 0.8 g; vanilla 2.2 g; perfumer's alcohol (neutral carrier) 42.5 g.
1. Wash and dry a glass bottle and funnel; wear gloves, keep from flames, weigh on a 0.1 g kitchen scale.
2. Add vanilla, tonka bean, cacao, then tuberose and jasmine sambac, then almond and coffee. Swirl 1 minute.
3. Add alcohol, cap, shake gently 30 seconds.
4. Macerate cool and dark 14 days, shaking daily the first week. Cure 2 more weeks (4 total); paper-filter only if cloudy, then bottle and date-label.
Safety: patch-test one spray on the inner elbow; wait 24-48 hours before wearing. Stop if itching, redness or burning. Avoid eyes and broken/freshly shaved skin; do not ingest; keep from children and heat.
"""

DEFAULT_OUTPUT_PATH = Path("/output/entry.txt")
EXPECTED_TOTAL_G = 50.0


@dataclass(frozen=True)
class Ingredient:
    """One weighed component, with the exact label used in the recipe."""

    name: str
    grams: float
    label: str


INGREDIENTS = (
    Ingredient("almond", 0.6, "Almond 0.6 g"),
    Ingredient("coffee", 1.0, "coffee 1.0 g"),
    Ingredient("tuberose", 1.3, "tuberose 1.3 g"),
    Ingredient("jasmine sambac", 1.1, "jasmine sambac 1.1 g"),
    Ingredient("tonka bean", 0.5, "tonka bean 0.5 g"),
    Ingredient("cacao", 0.8, "cacao 0.8 g"),
    Ingredient("vanilla", 2.2, "vanilla 2.2 g"),
    Ingredient(
        "perfumer's alcohol",
        42.5,
        "perfumer's alcohol (neutral carrier) 42.5 g",
    ),
)


def validate_formula(
    entry: str = ENTRY,
    ingredients: tuple[Ingredient, ...] = INGREDIENTS,
) -> float:
    """Check the recipe is internally consistent; return fragrance load %.

    Raises ValueError if any weight is non-positive, if the weights do not
    sum to the stated batch size, if an ingredient label is missing from
    the recipe text (so the printed recipe can never silently drift from
    the checked formula), or if the carrier is not the largest component.
    """
    if not ingredients:
        raise ValueError("formula has no ingredients")
    for ingredient in ingredients:
        if ingredient.grams <= 0:
            raise ValueError(f"{ingredient.name}: weight must be positive")
        if ingredient.label not in entry:
            raise ValueError(
                f"{ingredient.name}: label {ingredient.label!r} "
                "not found in recipe text"
            )
    total_g = sum(ingredient.grams for ingredient in ingredients)
    if abs(total_g - EXPECTED_TOTAL_G) > 1e-9:
        raise ValueError(
            f"weights sum to {total_g:.4f} g, expected {EXPECTED_TOTAL_G:.1f} g"
        )
    carrier = max(ingredients, key=lambda ingredient: ingredient.grams)
    if "alcohol" not in carrier.name:
        raise ValueError("the alcohol carrier should be the largest component")
    fragrance_g = total_g - carrier.grams
    return fragrance_g / total_g * 100.0


def write_entry(path: Path, entry: str = ENTRY) -> str:
    """Write ``entry`` to ``path`` atomically; return its SHA-256 hex digest.

    The text goes to a temporary file in the same directory, is flushed to
    disk, given world-readable permissions, then renamed over the target,
    so a crash mid-write can never leave a truncated recipe behind. The
    result is read back and compared byte for byte before returning.
    """
    data = entry.encode("utf-8")
    digest = hashlib.sha256(data).hexdigest()
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=path.parent, prefix=path.name + ".", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "wb") as tmp_file:
            tmp_file.write(data)
            tmp_file.flush()
            os.fsync(tmp_file.fileno())
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise
    written = path.read_bytes()
    if written != data:
        raise OSError(
            f"read-back mismatch for {path}: wrote {len(data)} bytes, "
            f"read {len(written)} bytes"
        )
    return digest


def output_path() -> Path:
    """Target path, overridable via ENTRY_OUTPUT_PATH for local testing."""
    return Path(os.environ.get("ENTRY_OUTPUT_PATH", DEFAULT_OUTPUT_PATH))


def main() -> None:
    fragrance_load_pct = validate_formula()
    path = output_path()
    digest = write_entry(path)
    size = len(ENTRY.encode("utf-8"))
    print(
        f"Wrote {path} ({size} bytes, sha256={digest}, "
        f"fragrance load {fragrance_load_pct:.1f}% of {EXPECTED_TOTAL_G:.0f} g)"
    )


if __name__ == "__main__":
    main()
