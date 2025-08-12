# analytics/assistant.py
from __future__ import annotations
import re
from dataclasses import dataclass
from typing import List

# ---- Simple rule-based NLP for offline demo ----

_KEYWORDS = {
    "ear": ["ear", "itchy ear", "scratching ear", "earwax", "otitis", "ear discharge", "red ear"],
    "skin": ["skin", "itch", "itching", "rash", "alopecia", "redness", "dermatitis", "flea"],
    "gi": ["vomit", "vomiting", "loose stool", "diarrhea", "gastro", "not eating", "vomitted", "nausea"],
    "resp": ["cough", "sneeze", "sneezing", "runny nose", "kennel", "breathing"],
    "joint": ["limp", "limping", "stiff", "joint", "pain", "arthritic", "difficulty rising"],
    "uti": ["urine", "urinating", "frequent", "straining", "urinary", "bloody urine"],
    "parasite": ["ticks", "fleas", "worms", "maggots", "mites"],
    "fever": ["fever", "hot", "heat"],
    "weight": ["weight", "kg", "kgs", "pounds", "lb", "lbs"],
    "temp": ["temp", "temperature", "°f", "f", "°c", "c"],
}

# (name, keyword_aliases, diagnosis, medication, dosage, plan_list, tags)
_RULES = [
    ("otitis", ["ear"], "Otitis externa", "Amoxicillin 250mg", "1 capsule twice daily for 7 days",
     ["Clean ears as instructed", "Start oral antibiotics", "Recheck in 7–10 days"], ["Infection", "ENT"]),
    ("dermatitis", ["skin"], "Dermatitis", "Cefpodoxime 100mg", "1 tablet daily for 10 days",
     ["Antibiotic/anti-itch plan", "Consider flea control", "Medicated bath as advised"], ["Dermatology", "Allergy"]),
    ("gastro", ["gi"], "Gastroenteritis", "Metronidazole 250mg", "1 tablet twice daily for 5 days",
     ["Bland diet", "Encourage fluids", "Recheck if no improvement"], ["GI"]),
    ("resp", ["resp"], "Kennel cough", "Doxycycline 100mg", "1 capsule daily for 10 days",
     ["Limit activity", "Monitor cough/breathing", "Return if worsening"], ["Respiratory"]),
    ("arthritis", ["joint"], "Arthritis", "Carprofen 75mg", "1 tablet daily with food",
     ["Controlled exercise", "Joint supplements as advised"], ["Orthopedic", "Pain"]),
    ("uti", ["uti"], "Urinary tract infection", "Enrofloxacin 50mg", "1 tablet twice daily for 7 days",
     ["Encourage water intake", "Recheck urinalysis after course"], ["Urology", "Infection"]),
]

# ✅ FIXED: 5-tuple (diag, med, dose, plan_list, tags)
_DEFAULT = (
    "General check / non-specific", "", "", 
    ["Exam, hydration, monitor signs", "Return if not improving"], 
    ["General"]
)

@dataclass
class SOAP:
    subjective: str
    objective: str
    assessment: str
    plan: str
    diagnosis: str
    medication: str
    dosage: str
    instructions: str
    tags: List[str]
    reasons: List[str]  # explanations of which rules fired


def _has_any(text: str, keys: list[str]) -> bool:
    t = text.lower()
    return any(k in t for k in keys)


def _extract_numbers(text: str) -> dict:
    """Try to find weight (kg) and temperature in the text."""
    t = text.lower()
    info: dict = {}
    m = re.search(r"(\d+(\.\d+)?)\s*(kg|kgs|kilograms?)", t)
    if m:
        info["weight_kg"] = float(m.group(1))
    m = re.search(r"(temp(erature)?\s*[:=]?\s*)?(\d{2,3}(\.\d+)?)\s*°?\s*([fc])", t)
    if m:
        info["temp"] = f"{m.group(3)} °{m.group(5).upper()}"
    return info


def _choose_rule(text: str) -> tuple[str, str, str, list[str], list[str], list[str]]:
    """Return (diagnosis, medication, dosage, plan_list, tags, reasons)."""
    reasons: List[str] = []
    for name, keys_alias, diag, med, dose, plan, tags in _RULES:
        hit = False
        for alias in keys_alias:
            if _has_any(text, _KEYWORDS.get(alias, [])):
                reasons.append(f"Matched {name} via keywords: {', '.join(_KEYWORDS.get(alias, []))}")
                hit = True
        if hit:
            return diag, med, dose, plan, tags, reasons
    diag, med, dose, plan, tags = _DEFAULT
    reasons.append("No specific pattern; using general template.")
    return diag, med, dose, plan, tags, reasons


def generate_soap(owner_text: str) -> SOAP:
    """Create SOAP + prescription suggestion from free-text owner narrative."""
    owner_text = (owner_text or "").strip() or "Owner reports concerns; further details not provided."

    vitals = _extract_numbers(owner_text)
    diag, med, dose, plan_list, tags, reasons = _choose_rule(owner_text)

    subjective = owner_text
    objective_bits = []
    if "weight_kg" in vitals:
        objective_bits.append(f"Weight ~ {vitals['weight_kg']} kg")
    if "temp" in vitals:
        objective_bits.append(f"Temperature ~ {vitals['temp']}")
    if not objective_bits:
        objective_bits.append("Vitals not provided; exam recommended.")
    objective = "; ".join(objective_bits)

    assessment = diag
    plan = "; ".join(plan_list)
    instructions = f"{plan}. Ensure hydration. Complete medications as prescribed. Recheck if no improvement."

    return SOAP(
        subjective=subjective,
        objective=objective,
        assessment=assessment,
        plan=plan,
        diagnosis=assessment,
        medication=med or "",
        dosage=dose or "",
        instructions=instructions,
        tags=tags,
        reasons=reasons,
    )


def make_discharge_en(pet_name: str, soap: SOAP) -> str:
    pet = pet_name or "Patient"
    t = []
    t.append(f"Discharge Note — {pet}")
    t.append("")
    t.append("Assessment: " + soap.assessment)
    t.append("Medication: " + (soap.medication or "—"))
    t.append("Dosage: " + (soap.dosage or "—"))
    t.append("Instructions: " + soap.instructions)
    t.append("")
    t.append("Important:")
    t.append("• Do not stop medication without veterinary advice.")
    t.append("• Ensure adequate drinking water; provide a balanced diet.")
    t.append("• Recheck in 7–10 days, or return earlier if symptoms worsen.")
    return "\n".join(t)


# Backward-compat alias used by the UI
def make_tamil_discharge(pet_name: str, soap: SOAP) -> str:
    return make_discharge_en(pet_name, soap)
