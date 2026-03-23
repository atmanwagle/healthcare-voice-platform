"""Medical coding lookup tools for ICD-10, CPT, and HCPCS codes."""

from __future__ import annotations

from typing import Optional

from agents import function_tool


_ICD10_CODES = {
    "Z00.00": "Encounter for general adult medical examination without abnormal findings",
    "R53.83": "Other fatigue",
    "M54.5": "Low back pain",
    "M17.11": "Primary osteoarthritis, right knee",
    "M17.12": "Primary osteoarthritis, left knee",
    "M25.561": "Pain in right knee",
    "M25.562": "Pain in left knee",
    "E11.9": "Type 2 diabetes mellitus without complications",
    "E11.65": "Type 2 diabetes mellitus with hyperglycemia",
    "E78.5": "Dyslipidemia, unspecified",
    "I10": "Essential (primary) hypertension",
    "I25.10": "Atherosclerotic heart disease of native coronary artery without angina",
    "J06.9": "Acute upper respiratory infection, unspecified",
    "J45.20": "Mild intermittent asthma, uncomplicated",
    "J45.40": "Moderate persistent asthma, uncomplicated",
    "F32.1": "Major depressive disorder, single episode, moderate",
    "F41.1": "Generalized anxiety disorder",
    "G43.909": "Migraine, unspecified, not intractable, without status migrainosus",
    "K21.0": "Gastro-esophageal reflux disease with esophagitis",
    "N39.0": "Urinary tract infection, site not specified",
    "L40.0": "Psoriasis vulgaris",
    "M06.9": "Rheumatoid arthritis, unspecified",
    "C50.911": "Malignant neoplasm of unspecified site of right female breast",
    "Z12.31": "Encounter for screening mammogram for malignant neoplasm of breast",
}

_CPT_CODES = {
    "99213": "Office/outpatient visit, established patient, low complexity (15-29 min)",
    "99214": "Office/outpatient visit, established patient, moderate complexity (30-39 min)",
    "99215": "Office/outpatient visit, established patient, high complexity (40-54 min)",
    "99203": "Office/outpatient visit, new patient, low complexity (30-44 min)",
    "99204": "Office/outpatient visit, new patient, moderate complexity (45-59 min)",
    "99205": "Office/outpatient visit, new patient, high complexity (60-74 min)",
    "85025": "Complete blood count (CBC) with automated differential",
    "80053": "Comprehensive metabolic panel",
    "80061": "Lipid panel",
    "81001": "Urinalysis, automated with microscopy",
    "36415": "Collection of venous blood by venipuncture",
    "71046": "Chest X-ray, 2 views",
    "72148": "MRI lumbar spine without contrast",
    "72141": "MRI cervical spine without contrast",
    "73721": "MRI joint of lower extremity without contrast",
    "77067": "Screening mammography, bilateral",
    "93000": "Electrocardiogram (ECG/EKG), 12-lead, with interpretation",
    "93306": "Echocardiography, transthoracic, complete",
    "20610": "Arthrocentesis, aspiration/injection, major joint",
    "27447": "Total knee arthroplasty (replacement)",
    "29881": "Arthroscopy, knee, with meniscectomy",
    "43239": "Esophagogastroduodenoscopy (EGD), with biopsy",
    "45378": "Colonoscopy, diagnostic",
    "45380": "Colonoscopy with biopsy",
    "90834": "Psychotherapy, 45 minutes",
    "90837": "Psychotherapy, 60 minutes",
    "96372": "Therapeutic injection, subcutaneous or intramuscular",
}

_HCPCS_CODES = {
    "J0135": "Injection, adalimumab (Humira), 20 mg",
    "J1745": "Injection, infliximab (Remicade), 10 mg",
    "J3490": "Unclassified drugs",
    "J7325": "Hyaluronan for intra-articular injection (Synvisc), per dose",
    "Q0138": "Injection, ferric carboxymaltose (Injectafer), 1 mg",
    "A4253": "Blood glucose test strips",
    "E0601": "Continuous positive airway pressure (CPAP) device",
    "L1832": "Knee orthosis, adjustable",
    "G0101": "Cervical or vaginal cancer screening; pelvic and clinical breast exam",
    "G0104": "Colorectal cancer screening; flexible sigmoidoscopy",
    "G0121": "Colorectal cancer screening; colonoscopy on individual not meeting criteria for high risk",
}


@function_tool
def lookup_icd10(code: Optional[str] = None, search: Optional[str] = None) -> str:
    """Look up an ICD-10 diagnosis code or search by description.
    Provide a code (e.g. 'M54.5') or a search term (e.g. 'diabetes', 'knee pain').
    """
    if code:
        code = code.strip().upper()
        desc = _ICD10_CODES.get(code)
        if desc:
            return f"ICD-10 {code}: {desc}"
        return f"ICD-10 code '{code}' not found in the reference database."

    if search:
        s = search.lower()
        matches = [(c, d) for c, d in _ICD10_CODES.items() if s in d.lower() or s in c.lower()]
        if matches:
            return "\n".join(f"ICD-10 {c}: {d}" for c, d in matches)
        return f"No ICD-10 codes found matching '{search}'."

    return "Please provide either a code or search term."


@function_tool
def lookup_cpt(code: Optional[str] = None, search: Optional[str] = None) -> str:
    """Look up a CPT procedure code or search by description.
    Provide a code (e.g. '99213') or a search term (e.g. 'MRI', 'office visit').
    """
    if code:
        code = code.strip()
        desc = _CPT_CODES.get(code)
        if desc:
            return f"CPT {code}: {desc}"
        return f"CPT code '{code}' not found in the reference database."

    if search:
        s = search.lower()
        matches = [(c, d) for c, d in _CPT_CODES.items() if s in d.lower() or s in c.lower()]
        if matches:
            return "\n".join(f"CPT {c}: {d}" for c, d in matches)
        return f"No CPT codes found matching '{search}'."

    return "Please provide either a code or search term."


@function_tool
def lookup_hcpcs(code: Optional[str] = None, search: Optional[str] = None) -> str:
    """Look up an HCPCS Level II code or search by description.
    Provide a code (e.g. 'J0135') or a search term (e.g. 'injection', 'CPAP').
    """
    if code:
        code = code.strip().upper()
        desc = _HCPCS_CODES.get(code)
        if desc:
            return f"HCPCS {code}: {desc}"
        return f"HCPCS code '{code}' not found in the reference database."

    if search:
        s = search.lower()
        matches = [(c, d) for c, d in _HCPCS_CODES.items() if s in d.lower() or s in c.lower()]
        if matches:
            return "\n".join(f"HCPCS {c}: {d}" for c, d in matches)
        return f"No HCPCS codes found matching '{search}'."

    return "Please provide either a code or search term."


@function_tool
def map_diagnosis_to_codes(description: str) -> str:
    """Given a natural-language diagnosis description, suggest likely ICD-10 and CPT codes.
    For example: 'patient has low back pain' or 'type 2 diabetes checkup'.
    """
    desc_lower = description.lower()

    icd_matches = [(c, d) for c, d in _ICD10_CODES.items() if any(w in d.lower() for w in desc_lower.split() if len(w) > 3)]
    cpt_matches = [(c, d) for c, d in _CPT_CODES.items() if any(w in d.lower() for w in desc_lower.split() if len(w) > 3)]

    lines = [f"Code suggestions for: \"{description}\"", ""]
    if icd_matches:
        lines.append("Suggested ICD-10 codes:")
        for c, d in icd_matches[:5]:
            lines.append(f"  {c}: {d}")
    else:
        lines.append("No specific ICD-10 matches found — use a more specific description.")

    lines.append("")
    if cpt_matches:
        lines.append("Relevant CPT codes:")
        for c, d in cpt_matches[:5]:
            lines.append(f"  {c}: {d}")
    else:
        lines.append("No specific CPT matches found.")

    return "\n".join(lines)
