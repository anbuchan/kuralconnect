"""Deterministic Tamil, Tanglish, and English voice transcript parser.

Extracts structured vendor inventory fields without assuming fixed positional
number ordering. Instead, every numeric mention is bound to its role using
surrounding unit, currency, availability, and minimum-price context cues.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

from app.config import DEFAULT_DELIVERY_INFO, DEFAULT_VENDOR_NAME
from app.models import ExtractedInventoryData, VoiceParseResponse

TAMIL_DIGITS_MAP = str.maketrans("௦௧௨௩௪௫௬௭௮௯०१२३४५६७८९", "01234567890123456789")

UNIT_CANONICAL: dict[str, str] = {
    "box": "box",
    "boxes": "boxes",
    "dabba": "boxes",
    "பாக்ஸ்": "boxes",
    "डिब्बा": "boxes",
    "packet": "packet",
    "packets": "packets",
    "pkt": "packet",
    "pkts": "packets",
    "pack": "pack",
    "packs": "packs",
    "பாக்கெட்": "packet",
    "पैकेट": "packet",
    "plate": "plate",
    "plates": "plates",
    "தட்டு": "plates",
    "प्लेट": "plates",
    "muzham": "muzham",
    "moolam": "muzham",
    "முழம்": "muzham",
    "kg": "kg",
    "kilo": "kg",
    "kilos": "kg",
    "கிலோ": "kg",
    "किलो": "kg",
    "gram": "grams",
    "grams": "grams",
    "g": "grams",
    "litre": "litre",
    "litres": "litres",
    "liter": "litre",
    "liters": "litres",
    "piece": "piece",
    "pieces": "pieces",
    "pcs": "pcs",
    "pc": "pcs",
    "பீஸ்": "pcs",
    "bottle": "bottle",
    "bottles": "bottles",
    "cup": "cup",
    "cups": "cups",
    "bunch": "bunch",
    "bunches": "bunches",
    "dozen": "dozen",
    "दर्जन": "dozen",
    "bag": "bag",
    "bags": "bags",
    "glass": "glass",
    "glasses": "glasses",
    "set": "set",
    "sets": "sets",
}

PRICE_CUES = {
    "rupee",
    "rupees",
    "rooba",
    "rubai",
    "ruba",
    "rs",
    "inr",
    "price",
    "rate",
    "each",
    "per",
    "mrp",
    "விலை",
    "ரூபாய்",
    "ரூபா",
    "ரூ",
    "रुपये",
    "रुपया",
    "रुपए",
    "कीमत",
    "दाम",
}

MIN_CUES = {
    "minimum",
    "min",
    "below",
    "atleast",
    "final",
    "last",
    "lowest",
    "floor",
    "vendam",
    "kuraivu",
    "குறைந்தபட்சம்",
    "குறைந்தபட்ச",
    "கடைசி",
    "கீழே",
    "न्यूनतम",
    "कम",
}

AVAILABILITY_READY_CUES = {
    "ready",
    "available",
    "stock",
    "irukku",
    "iruku",
    "thayar",
    "தயார்",
    "இருக்கு",
    "வந்திருக்கு",
    "வந்துள்ளது",
    "வந்துருக்கு",
    "तैयार",
    "ताजा",
    "ताज़ा",
}

AVAILABILITY_OUT_CUES = {
    "sold out",
    "out of stock",
    "empty",
    "finished",
    "illai",
    "இல்லை",
    "முடிந்தது",
    "खत्म",
}

FILLER_WORDS = {
    "innaiku",
    "intha",
    "indha",
    "today",
    "now",
    "available",
    "ready",
    "stock",
    "irukku",
    "iruku",
    "thayar",
    "only",
    "per",
    "each",
    "price",
    "rate",
    "listed",
    "selling",
    "at",
    "for",
    "is",
    "are",
    "of",
    "and",
    "with",
    "to",
    "from",
    "atleast",
    "least",
    "below",
    "minimum",
    "min",
    "final",
    "last",
    "lowest",
    "floor",
    "vendam",
    "kuraivu",
    "rupee",
    "rupees",
    "rooba",
    "rubai",
    "ruba",
    "rs",
    "inr",
    "ku",
    "illa",
    "இன்று",
    "தயார்",
    "இருக்கு",
    "வந்திருக்கு",
    "வந்துள்ளது",
    "வந்துருக்கு",
    "விலை",
    "ரூபாய்",
    "ரூபா",
    "ரூ",
    "குறைந்தபட்சம்",
    "குறைந்தபட்ச",
    "கடைசி",
    "கீழே",
    "வெறும்",
    "आज",
    "ताजा",
    "ताज़ा",
    "तैयार",
    "रुपये",
    "रुपया",
    "रुपए",
    "कीमत",
    "दाम",
    "न्यूनतम",
    "कम",
    "से",
    "है",
    "हैं",
    "आया",
}

WORD_NUMBERS = {
    "one": 1,
    "oru": 1,
    "ஒரு": 1,
    "एक": 1,
    "two": 2,
    "rendu": 2,
    "இரண்டு": 2,
    "दो": 2,
    "three": 3,
    "moonu": 3,
    "மூன்று": 3,
    "तीन": 3,
    "four": 4,
    "naalu": 4,
    "நான்கு": 4,
    "चार": 4,
    "five": 5,
    "anju": 5,
    "ஐந்து": 5,
    "पांच": 5,
    "पाँच": 5,
    "six": 6,
    "ஆறு": 6,
    "छह": 6,
    "seven": 7,
    "ஏழு": 7,
    "सात": 7,
    "eight": 8,
    "எட்டு": 8,
    "आठ": 8,
    "nine": 9,
    "ஒன்பது": 9,
    "नौ": 9,
    "ten": 10,
    "pathu": 10,
    "பத்து": 10,
    "दस": 10,
    "fifteen": 15,
    "பதினைந்து": 15,
    "पंद्रह": 15,
    "twenty": 20,
    "iruvathu": 20,
    "இருபது": 20,
    "बीस": 20,
    "twentyfive": 25,
    "பच्चीस": 25,
    "पच्चीस": 25,
    "thirty": 30,
    "muppathu": 30,
    "முப்பது": 30,
    "तीस": 30,
    "forty": 40,
    "narpathu": 40,
    "நாற்பது": 40,
    "चालीस": 40,
    "fifty": 50,
    "aimbathu": 50,
    "ஐம்பது": 50,
    "पचास": 50,
    "sixty": 60,
    "அறுபது": 60,
    "साठ": 60,
    "seventy": 70,
    "எழுபது": 70,
    "सत्तर": 70,
    "eighty": 80,
    "எண்பது": 80,
    "अस्सी": 80,
    "ninety": 90,
    "தொண்ணூறு": 90,
    "नब्बे": 90,
    "hundred": 100,
    "நூறு": 100,
    "सौ": 100,
}

PRODUCT_ALIASES = {
    "தக்காளி": "Tomato",
    "टमाटर": "Tomato",
    "வெங்காயம்": "Onion",
    "प्याज": "Onion",
    "உருளைக்கிழங்கு": "Potato",
    "आलू": "Potato",
}

NUMBER_PATTERN = re.compile(r"(?<!\w)(?:₹|rs\.?\s*)?(\d+(?:\.\d+)?)(?!\w)", re.IGNORECASE)


@dataclass
class NumericCandidate:
    value: float
    start: int
    end: int
    has_currency_prefix: bool
    before_tokens: list[str]
    after_tokens: list[str]
    clause: str
    min_score: float = 0.0
    qty_score: float = 0.0
    price_score: float = 0.0
    matched_unit: Optional[str] = None


def _normalize_text(text: str) -> str:
    normalized = text.translate(TAMIL_DIGITS_MAP)
    # Separate currency symbol attached to words/numbers like ₹150 or Rs.150
    normalized = re.sub(r"₹\s*", "₹ ", normalized)
    normalized = re.sub(r"\brs\.?\s*(?=\d)", "rs ", normalized, flags=re.IGNORECASE)
    # Convert spoken Tamil / Hindi / English number words when they stand as whole tokens
    tokens = re.findall(r"\S+", normalized)
    converted: list[str] = []
    for tok in tokens:
        m = re.match(r"^([^.,!?;:/()]*)([.,!?;:/()]*)$", tok)
        if m:
            stem, punct = m.group(1), m.group(2)
            num_val = WORD_NUMBERS.get(stem.lower())
            if num_val is not None:
                converted.append(f"{num_val}{punct}")
                continue
        converted.append(tok)
    return " ".join(converted)


def _tokenize_clause(segment: str) -> list[str]:
    cleaned = re.sub(r"[.,!?;:/()]+", " ", segment.lower())
    return [tok for tok in cleaned.split() if tok]


def _extract_vendor_override(text: str) -> tuple[Optional[str], str]:
    pattern = re.compile(
        r"^(?:vendor|shop|store|from)\s+([a-zA-Z][a-zA-Z\s'&-]{2,35}?)\s*[:,-]\s*(.+)$",
        re.IGNORECASE,
    )
    match = pattern.match(text)
    if match:
        return " ".join(match.group(1).strip().split()).title(), match.group(2).strip()
    return None, text


def _extract_delivery_info(text: str, default_delivery: str) -> tuple[str, list[tuple[int, int]]]:
    patterns = [
        re.compile(r"(?:free\s+delivery|home\s+delivery|local\s+delivery|delivery\s+available(?:\s+within\s+\d+\s*km)?|pickup\s+only|takeaway\s+only|pickup\s*(?:and|&)\s*delivery)", re.IGNORECASE),
        re.compile(r"(?:within\s+\d+\s*km\s*(?:delivery)?)", re.IGNORECASE),
    ]
    spans: list[tuple[int, int]] = []
    found: list[str] = []
    for pat in patterns:
        for m in pat.finditer(text):
            spans.append((m.start(), m.end()))
            found.append(m.group(0).strip())
    if found:
        return ", ".join(dict.fromkeys(found)).capitalize(), spans
    return default_delivery, spans


def _score_candidate(cand: NumericCandidate) -> None:
    before_near = cand.before_tokens[-3:]
    after_near = cand.after_tokens[:3]
    before_set = set(before_near)
    after_set = set(after_near)
    clause_tokens = set(_tokenize_clause(cand.clause))

    # 1. Minimum price cues (strongest when right before or right after number)
    if before_near and before_near[-1] in MIN_CUES:
        cand.min_score += 10.0
    elif before_set & MIN_CUES:
        cand.min_score += 7.0
    if after_near and after_near[0] in MIN_CUES:
        cand.min_score += 8.0
    elif after_set & MIN_CUES:
        cand.min_score += 5.0
    if "at" in before_near[-2:] and "least" in before_near[-1:]:
        cand.min_score += 10.0

    # 2. Quantity + unit cues
    if after_near:
        first_after = after_near[0]
        if first_after in UNIT_CANONICAL:
            cand.qty_score += 11.0
            cand.matched_unit = UNIT_CANONICAL[first_after]
        elif len(after_near) > 1 and after_near[1] in UNIT_CANONICAL:
            cand.qty_score += 7.0
            cand.matched_unit = UNIT_CANONICAL[after_near[1]]
        if first_after in AVAILABILITY_READY_CUES:
            cand.qty_score += 4.5
    if before_near:
        if before_near[-1] in {"qty", "quantity", "stock", "available", "ready", "only"}:
            cand.qty_score += 5.0
        if before_near[-1] in UNIT_CANONICAL:
            cand.qty_score += 4.0
            cand.matched_unit = cand.matched_unit or UNIT_CANONICAL[before_near[-1]]

    # 3. Listed price cues
    if cand.has_currency_prefix:
        cand.price_score += 8.0
    if before_set & PRICE_CUES:
        cand.price_score += 7.0
    if after_near and after_near[0] in PRICE_CUES:
        cand.price_score += 9.0
    elif after_set & PRICE_CUES:
        cand.price_score += 6.0

    # If strongly marked as minimum, suppress listed price score unless clause has both
    if cand.min_score >= 7.0:
        cand.price_score = max(0.0, cand.price_score - 6.0)

    # Extra disambiguation when clause mentions ready/stock without unit
    if (clause_tokens & AVAILABILITY_READY_CUES) and not (clause_tokens & PRICE_CUES) and not (clause_tokens & MIN_CUES):
        cand.qty_score += 2.5


def _build_candidates(text: str) -> list[NumericCandidate]:
    candidates: list[NumericCandidate] = []
    for match in NUMBER_PATTERN.finditer(text):
        raw_token = match.group(0).lower()
        val = float(match.group(1))
        has_currency_prefix = "₹" in raw_token or "rs" in raw_token

        # Bound context window at comma/semicolon/sentence boundaries
        left_dot = text.rfind(". ", 0, match.start())
        left_sep = max(text.rfind(",", 0, match.start()), text.rfind(";", 0, match.start()), left_dot)
        right_comma = text.find(",", match.end())
        right_semi = text.find(";", match.end())
        right_dot = text.find(". ", match.end())
        right_candidates = [idx for idx in (right_comma, right_semi, right_dot) if idx != -1]
        right_sep = min(right_candidates) if right_candidates else len(text)

        clause_left = left_sep + 1 if left_sep != -1 else 0
        clause = text[clause_left:right_sep]

        before_slice = text[clause_left:match.start()]
        after_slice = text[match.end():right_sep]

        # Also stop after_slice before the next numeric mention inside the same clause
        next_num = NUMBER_PATTERN.search(after_slice)
        if next_num:
            after_slice = after_slice[: next_num.start()]

        prev_num_matches = list(NUMBER_PATTERN.finditer(before_slice))
        if prev_num_matches:
            before_slice = before_slice[prev_num_matches[-1].end():]

        cand = NumericCandidate(
            value=val,
            start=match.start(),
            end=match.end(),
            has_currency_prefix=has_currency_prefix,
            before_tokens=_tokenize_clause(before_slice),
            after_tokens=_tokenize_clause(after_slice),
            clause=clause,
        )
        _score_candidate(cand)
        candidates.append(cand)

    return candidates


def _extract_product_name(
    text: str,
    candidates: list[NumericCandidate],
    delivery_spans: list[tuple[int, int]],
) -> str:
    # Mask numeric spans and delivery spans out of the transcript
    chars = list(text)
    for cand in candidates:
        for i in range(cand.start, cand.end):
            chars[i] = " "
    for s, e in delivery_spans:
        for i in range(s, min(e, len(chars))):
            chars[i] = " "
    masked = "".join(chars)
    masked = re.sub(r"[₹.,!?;:/()]+", " ", masked)

    tokens = [tok for tok in masked.split() if tok]
    kept: list[str] = []
    for tok in tokens:
        low = tok.lower()
        if low in FILLER_WORDS or low in UNIT_CANONICAL or low in PRICE_CUES or low in MIN_CUES:
            continue
        if low in {"at", "least", "each", "available", "delivery", "pickup"}:
            continue
        kept.append(tok)

    if not kept:
        return "Daily Special Item"

    # Translate single-word common produce names cleanly when appropriate
    if len(kept) == 1 and kept[0] in PRODUCT_ALIASES:
        return PRODUCT_ALIASES[kept[0]]

    # Title-case ASCII/Latin words while leaving Tamil/Devanagari Unicode words intact
    formatted = [w.capitalize() if re.search(r"[a-zA-Z]", w) and not w.isupper() else w for w in kept]
    return " ".join(formatted[:6])


def _detect_availability(text: str, qty: Optional[int]) -> str:
    lowered = text.lower()
    if any(cue in lowered for cue in AVAILABILITY_OUT_CUES) or qty == 0:
        return "Out of Stock"
    if "limited" in lowered or (qty is not None and 0 < qty <= 5):
        return "Limited Stock"
    if any(cue in lowered for cue in AVAILABILITY_READY_CUES):
        return "Ready Now"
    return "In Stock"


def _format_price(val: Optional[float]) -> str:
    if val is None:
        return "unspecified"
    if float(val).is_integer():
        return f"₹{int(val)}"
    return f"₹{val:.2f}"


def parse_vendor_transcript(
    transcript: str,
    vendor_name: Optional[str] = None,
    delivery_info: Optional[str] = None,
) -> VoiceParseResponse:
    """Parse Tamil, Tanglish, or English vendor speech into strict structured data."""
    normalized = _normalize_text(transcript)
    override_vendor, working_text = _extract_vendor_override(normalized)
    resolved_vendor = (override_vendor or (vendor_name or "").strip() or DEFAULT_VENDOR_NAME)
    default_delivery = (delivery_info or "").strip() or DEFAULT_DELIVERY_INFO

    resolved_delivery, delivery_spans = _extract_delivery_info(working_text, default_delivery)
    candidates = _build_candidates(working_text)

    qty_cand: Optional[NumericCandidate] = None
    price_cand: Optional[NumericCandidate] = None
    min_cand: Optional[NumericCandidate] = None

    remaining = list(candidates)

    # 1. Assign minimum price first if clearly tagged
    min_sorted = sorted(remaining, key=lambda c: c.min_score, reverse=True)
    if min_sorted and min_sorted[0].min_score >= 5.0:
        min_cand = min_sorted[0]
        remaining.remove(min_cand)

    # 2. Assign quantity if clearly tagged by unit or stock context
    qty_sorted = sorted(remaining, key=lambda c: c.qty_score, reverse=True)
    if qty_sorted and qty_sorted[0].qty_score >= 4.0:
        qty_cand = qty_sorted[0]
        remaining.remove(qty_cand)

    # 3. Assign listed price if clearly tagged by currency/price cues
    price_sorted = sorted(remaining, key=lambda c: c.price_score, reverse=True)
    if price_sorted and price_sorted[0].price_score >= 5.0:
        price_cand = price_sorted[0]
        remaining.remove(price_cand)

    # 4. Track ambiguity reasons rather than guessing blindly
    ambiguity_reasons: list[str] = []

    # Check if there are unassigned numbers that cannot be confidently bound
    if remaining:
        ambiguity_reasons.append(
            f"Unlabeled number(s) detected ({', '.join(str(int(c.value) if c.value.is_integer() else c.value) for c in remaining)}) without clear unit or price keywords."
        )

    quantity: Optional[int] = None
    if qty_cand is not None:
        if not float(qty_cand.value).is_integer():
            ambiguity_reasons.append("Quantity should be a whole number; please confirm.")
        quantity = max(0, int(round(qty_cand.value)))
    else:
        # Check word numbers followed by a unit (e.g. "two dozen")
        tokens = _tokenize_clause(working_text)
        for idx, tok in enumerate(tokens[:-1]):
            if tok in WORD_NUMBERS and tokens[idx + 1] in UNIT_CANONICAL:
                quantity = WORD_NUMBERS[tok]
                unit = UNIT_CANONICAL[tokens[idx + 1]]
                break
        if quantity is None:
            ambiguity_reasons.append("Quantity and unit could not be identified clearly.")

    unit = qty_cand.matched_unit if (qty_cand and qty_cand.matched_unit) else "pcs"
    if qty_cand is not None and not qty_cand.matched_unit:
        # Look anywhere in transcript for a known unit
        for tok in _tokenize_clause(working_text):
            if tok in UNIT_CANONICAL:
                unit = UNIT_CANONICAL[tok]
                break

    listed_price: Optional[float] = round(price_cand.value, 2) if price_cand else None
    min_price: Optional[float] = round(min_cand.value, 2) if min_cand else None

    if listed_price is None:
        ambiguity_reasons.append("Listed selling price (in rupees) was not clearly detected.")

    if min_price is None and listed_price is not None:
        # If no minimum price was spoken, default safely and ask vendor to confirm
        min_price = listed_price
        ambiguity_reasons.append(
            f"Minimum bargaining price was not mentioned; defaulted to listed price ({_format_price(listed_price)}). Please confirm."
        )

    if listed_price is not None and min_price is not None and min_price > listed_price:
        ambiguity_reasons.append(
            f"Extracted minimum price ({_format_price(min_price)}) is higher than listed price ({_format_price(listed_price)})."
        )

    product_name = _extract_product_name(working_text, candidates, delivery_spans)
    if product_name == "Daily Special Item":
        ambiguity_reasons.append("Product name was unclear; please verify the item name.")

    availability = _detect_availability(working_text, quantity)
    is_ambiguous = len(ambiguity_reasons) > 0

    confidence = 0.96
    if is_ambiguous:
        confidence = max(0.35, round(0.9 - 0.18 * len(ambiguity_reasons), 2))

    qty_text = f"{quantity} {unit}" if quantity is not None else "unspecified quantity"
    listed_text = _format_price(listed_price)
    min_text = _format_price(min_price)

    if is_ambiguous:
        confirmation_prompt = (
            f"Please confirm before updating live inventory: {ambiguity_reasons[0]}"
        )
        speech_readback = (
            f"I heard {product_name}, {qty_text}, listed price {listed_text}, "
            f"minimum price {min_text}. Please check and confirm on screen."
        )
    else:
        confirmation_prompt = (
            f"Ready to publish {product_name}: {qty_text} at {listed_text} (min {min_text})."
        )
        speech_readback = (
            f"Confirmed draft for {resolved_vendor}: {quantity} {unit} of {product_name}, "
            f"selling at {int(listed_price) if listed_price and listed_price.is_integer() else listed_price} rupees, "
            f"minimum {int(min_price) if min_price and min_price.is_integer() else min_price} rupees. "
            f"Tap confirm to update storefront."
        )

    extracted = ExtractedInventoryData(
        vendor_name=resolved_vendor,
        product_name=product_name,
        quantity=quantity,
        unit=unit,
        listed_price=listed_price,
        min_price=min_price,
        availability=availability,
        delivery_info=resolved_delivery,
        original_transcript=transcript.strip(),
    )

    return VoiceParseResponse(
        extracted=extracted,
        is_ambiguous=is_ambiguous,
        needs_confirmation=True,
        ambiguity_reasons=ambiguity_reasons,
        confirmation_prompt=confirmation_prompt,
        speech_readback=speech_readback,
        confidence=confidence,
    )
