#!/usr/bin/env python3
"""Smoky Butter Noodles — make.fun entry (program/v1).

Writes a single complete recipe for upgrading one pack of instant
noodles to /output/entry.txt.

The upgrade: the pack's own seasoning sachet is bloomed in butter with
minced garlic and smoked paprika before the water goes in, so the
flavour coats every noodle. A soft egg, lime added off the heat, and
chilli oil finish a bowl that stays rich, balanced and not soggy.

Deterministic: identical bytes on every run. Standard library only.
"""

import hashlib
import os
import sys

RECIPE = """SMOKY BUTTER NOODLES
1 pack instant noodles (85g).
BROTH: 15g butter, 2 garlic cloves minced, 1 tsp smoked paprika, the seasoning, 400ml water.
PROTEIN: 80g chicken breast, sliced thin.
VEG: 60g mushrooms sliced, 50g baby spinach.
EGG: 1. TOPPINGS: 1 spring onion, 1 tsp sesame seeds, 1 tsp chilli oil, 1 lime wedge.
1. Boil egg 6.5 min, cool, peel, halve.
2. Medium heat: melt butter; fry garlic, paprika 30 sec; stir in seasoning, add water, boil.
3. Add noodles, chicken, mushrooms; cook 3 min medium-high.
4. Off heat, stir in spinach and lime juice; rest 1 min.
5. Serve noodles in broth with chicken, mushrooms, spinach; top with egg, spring onion, sesame, chilli oil.
VARIATIONS: (1) Peanut fire: swap butter for 1 tbsp peanut butter, add 1 tsp sriracha. (2) Meat-free: swap chicken for 100g tofu, cubed.
TIPS: (1) Blooming seasoning in butter coats every noodle. (2) Cook 30 sec under pack time; noodles finish in the broth, stay springy. (3) Lime goes in off heat so acid stays bright."""

# Gate from the kit RULES.txt: /output/entry.txt must be UTF-8 text of
# 1 to 1000 characters, not only white space.
MIN_CHARS = 1
MAX_CHARS = 1000

REQUIRED_SECTIONS = (
    "BROTH:", "PROTEIN:", "VEG:", "EGG:", "TOPPINGS:",
    "VARIATIONS:", "TIPS:",
)
EXPECTED_STEPS = 5
EXPECTED_TIPS = 3


def _fail(message):
    raise ValueError(message)


def validate(recipe):
    """Check the recipe against the gate and the brief's form."""
    if not isinstance(recipe, str):
        _fail("recipe must be text")
    if len(recipe) < MIN_CHARS or len(recipe) > MAX_CHARS:
        _fail("recipe must be %d-%d characters, got %d"
              % (MIN_CHARS, MAX_CHARS, len(recipe)))
    if not recipe.strip():
        _fail("recipe must not be only whitespace")
    if recipe.strip() != recipe:
        _fail("recipe must not start or end with whitespace")
    if any(ord(ch) < 32 and ch != "\n" for ch in recipe):
        _fail("recipe must not contain control characters")
    if not any(ch.isalpha() for ch in recipe):
        _fail("recipe must contain at least one letter")
    missing = [section for section in REQUIRED_SECTIONS
               if section not in recipe]
    if missing:
        _fail("recipe is missing required section(s): %s" % ", ".join(missing))
    # Exactly 5 numbered cooking steps: a missing step would fail the
    # brief, not just the gate, so check the count before writing.
    step_lines = [line for line in recipe.split("\n")
                  if line[:2] in ("1.", "2.", "3.", "4.", "5.")]
    if len(step_lines) != EXPECTED_STEPS:
        _fail("recipe must have exactly %d steps, got %d"
              % (EXPECTED_STEPS, len(step_lines)))
    # The count alone would let a duplicated or out-of-order step through
    # (two "3." lines and no "4.", say), so require 1-5 each exactly once,
    # in order.
    step_numbers = [int(line.split(".", 1)[0]) for line in step_lines]
    if step_numbers != list(range(1, EXPECTED_STEPS + 1)):
        _fail("recipe steps must be numbered 1-%d in order, got %s"
              % (EXPECTED_STEPS, step_numbers))
    tips_part = recipe.split("TIPS:", 1)[1]
    if tips_part.count("(") < EXPECTED_TIPS:
        _fail("recipe must have %d tips" % EXPECTED_TIPS)
    return True


def main():
    validate(RECIPE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    data = RECIPE.encode("utf-8")
    with open(path, "wb") as f:
        f.write(data)
    # Read-back check: the bytes on disk must be identical to the recipe.
    with open(path, "rb") as f:
        on_disk = f.read()
    if on_disk != data:
        raise SystemExit("read-back mismatch: entry.txt differs from the recipe")
    print("wrote %s (%d chars, %d bytes)" % (path, len(RECIPE), len(data)))
    print("sha256: %s" % hashlib.sha256(data).hexdigest())
    return 0


if __name__ == "__main__":
    sys.exit(main())
