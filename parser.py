"""
parser.py
---------
Takes a raw BLIP caption (a plain English sentence) and extracts
structured fashion metadata: color, category, and fit.

No ML involved — just string matching and a lookup table.
This is intentional: BLIP handles vision, the parser handles structure.

Usage:
    python parser.py
    
    Or import it into Flask later:
    from parser import parse_caption
    tags = parse_caption("a woman wearing a beige coat and white pants")
"""

# ---------------------------------------------------------------
# LOOKUP TABLES
# Add more words here as you test more images and find gaps.
# ---------------------------------------------------------------

COLOR_WORDS = [
    "black", "white", "grey", "gray", "beige", "cream", "ivory",
    "brown", "tan", "camel",
    "red", "burgundy", "maroon", "crimson",
    "pink", "blush", "rose", "fuchsia", "magenta",
    "orange", "coral", "peach",
    "yellow", "mustard", "gold",
    "green", "olive", "khaki", "mint", "forest",
    "blue", "navy", "cobalt", "denim", "sky",
    "purple", "lavender", "lilac", "violet", "plum",
    "floral", "striped", "plaid", "checkered", "printed",
    "multicolor", "colorful",
]

CATEGORY_WORDS = [
    "shirt", "t-shirt", "tee", "top", "blouse", "tank", "camisole",
    "jacket", "blazer", "coat", "trench", "puffer", "hoodie", "cardigan", "sweater",
    "jeans", "pants", "trousers", "shorts", "leggings", "skirt",
    "dress", "gown", "jumpsuit", "romper",
    "jersey", "sweatshirt", "tracksuit",
    "shoes", "sneakers", "boots", "heels", "sandals", "loafers",
    "bag", "handbag", "backpack",
    "scarf", "hat", "cap", "beanie",
]

# Fit is inferred from category since BLIP never describes it directly.
# "relaxed" = loose/casual, "fitted" = close to body, "oversized" = deliberately big
FIT_BY_CATEGORY = {
    "shirt":      "relaxed",
    "t-shirt":    "relaxed",
    "tee":        "relaxed",
    "top":        "fitted",
    "blouse":     "relaxed",
    "tank":       "fitted",
    "camisole":   "fitted",
    "jacket":     "slim",
    "blazer":     "slim",
    "coat":       "oversized",
    "trench":     "slim",
    "puffer":     "oversized",
    "hoodie":     "relaxed",
    "cardigan":   "relaxed",
    "sweater":    "relaxed",
    "sweatshirt": "relaxed",
    "jeans":      "slim",
    "pants":      "slim",
    "trousers":   "slim",
    "shorts":     "relaxed",
    "leggings":   "fitted",
    "skirt":      "a-line",
    "dress":      "fitted",
    "gown":       "fitted",
    "jumpsuit":   "relaxed",
    "romper":     "relaxed",
    "jersey":     "relaxed",
    "tracksuit":  "relaxed",
    "sneakers":   "true to size",
    "boots":      "true to size",
    "heels":      "true to size",
    "sandals":    "true to size",
}

# ---------------------------------------------------------------
# PARSER
# ---------------------------------------------------------------

def parse_caption(caption: str) -> dict:
    """
    Parse a BLIP caption into structured tags.

    Args:
        caption: Raw string from BLIP, e.g.
                 "a woman wearing a beige coat and white pants"

    Returns:
        A dict with keys: color, category, fit, raw_caption
        Any field BLIP didn't give enough info for is set to None.

    Examples:
        >>> parse_caption("a woman wearing a blue floral dress")
        {'color': 'blue', 'category': 'dress', 'fit': 'fitted', 'raw_caption': '...'}

        >>> parse_caption("a woman wearing a beige coat and white pants")
        {'color': 'beige', 'category': 'coat', 'fit': 'oversized', 'raw_caption': '...'}
    """
    words = caption.lower().split()

    # --- COLORS: collect ALL color words found in the caption ---
    colors = []
    for word in words:
        clean = word.strip(".,!?")
        if clean in COLOR_WORDS and clean not in colors:
            colors.append(clean)
    color = colors[0] if colors else None

    # --- CATEGORY: take the first garment word found ---
    category = None
    for word in words:
        clean = word.strip(".,!?")
        if clean in CATEGORY_WORDS:
            category = clean
            break

    # --- FIT: look up from category, fall back to None if unknown ---
    fit = FIT_BY_CATEGORY.get(category) if category else None

    return {
    "color":       color,
    "colors":      colors,
    "category":    category,
    "fit":         fit,
    "raw_caption": caption,
    }


# ---------------------------------------------------------------
# QUICK TEST — runs when you do: python parser.py
# Uses the exact 5 captions BLIP generated from your sample images.
# ---------------------------------------------------------------

if __name__ == "__main__":
    test_captions = [
        "a young boy wearing a blue and white shirt",
        "a woman wearing a beige coat and white pants",
        "a woman wearing a green and white football jersey and jeans",
        "a woman wearing a blue floral dress",
        "a woman standing in a bedroom wearing a white shirt and shorts",
    ]

    print("=" * 55)
    print("PARSER TEST — your 5 BLIP captions")
    print("=" * 55)

    for caption in test_captions:
        tags = parse_caption(caption)
        print(f"\nCaption : {caption}")
        print(f"  Color    : {tags['color']}")
        print(f"  Category : {tags['category']}")
        print(f"  Fit      : {tags['fit']}")

    print("\n" + "=" * 55)
    print("Done. Add more words to the lookup tables in parser.py")
    print("if any of the above came back as None.")
    print("=" * 55)