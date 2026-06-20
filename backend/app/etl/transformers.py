import re
import uuid
from typing import Dict, Any, Tuple

# Standard email regex
EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")

def clean_email(email_raw: Any) -> Tuple[str, bool]:
    """
    Cleans and validates emails. Trim, lowercase, matches regex.
    Explicitly flags '@gmail.om' as invalid, but keeps it.
    """
    if email_raw is None or str(email_raw).strip() == "" or str(email_raw).lower() == "nan":
        return "", False
    
    email = str(email_raw).strip().lower()
    
    # Check explicit typo
    if email.endswith("@gmail.om"):
        return email, False
        
    # Validate regex
    if not EMAIL_REGEX.match(email):
        return email, False
        
    return email, True

def normalize_phone(phone_val: Any) -> Tuple[str, str]:
    """
    Normalizes phone numbers.
    - Strips 'p:', spaces, non-digits.
    - Prepend '+213' for 9 digits (e.g. 556261210 -> +213556261210)
    - Replaces leading '0' with '+213' for 10 digits.
    - Strips international code if formatted as 213... to cast to +213...
    Returns: (phone_raw, phone_normalized)
    """
    if phone_val is None or str(phone_val).strip() == "" or str(phone_val).lower() == "nan":
        return "", ""
    
    phone_raw = str(phone_val).strip()
    
    # Clean phone
    cleaned = phone_raw
    if cleaned.lower().startswith("p:"):
        cleaned = cleaned[2:]
    
    # Keep only digits and '+'
    cleaned = "".join(c for c in cleaned if c.isdigit() or c == "+")
    
    # Remove leading/trailing whitespace
    cleaned = cleaned.strip()
    
    # Strip any occurrences of '+' to do digit checks
    digits_only = "".join(c for c in cleaned if c.isdigit())
    
    if len(digits_only) == 9:
        phone_normalized = "+213" + digits_only
    elif len(digits_only) == 10 and digits_only.startswith("0"):
        phone_normalized = "+213" + digits_only[1:]
    elif len(digits_only) == 12 and digits_only.startswith("213"):
        phone_normalized = "+" + digits_only
    else:
        # Fallback
        if cleaned.startswith("+"):
            phone_normalized = cleaned
        else:
            phone_normalized = "+" + cleaned if cleaned.isdigit() else cleaned
            
    return phone_raw, phone_normalized

def generate_prospect_id(email_or_phone: str) -> str:
    """
    Generates a deterministic UUID based on email or phone.
    Uses email if available, falls back to phone for phone-only sources.
    """
    identifier = (email_or_phone or "").lower().strip()
    if not identifier:
        return str(uuid.uuid4())
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, identifier))

def normalize_salesman(raw_name: Any, mapping_dict: Dict[str, str]) -> str:
    """
    Resolves a raw salesman name to normalized form based on mapping_dict.
    Fails back to 'Unassigned' if not mapped or null.
    """
    if raw_name is None or str(raw_name).strip() == "" or str(raw_name).lower() in ("nan", "null", "none"):
        return "Unassigned"
    
    raw_str = str(raw_name).strip()
    raw_lower = raw_str.lower()
    
    # Direct case-insensitive lookup
    for raw_key, normalized_val in mapping_dict.items():
        if raw_key.lower() == raw_lower:
            return normalized_val
            
    # Check if raw_str is already one of the normalized targets
    if raw_str in mapping_dict.values():
        return raw_str
        
    return "Unassigned"

def normalize_service(raw_service: Any) -> str:
    """
    Maps various raw service strings to canonical service codes:
    consulting, COM, academy, rentabilite, idarati
    """
    if raw_service is None or str(raw_service).strip() == "" or str(raw_service).lower() == "nan":
        return "consulting"  # default fallback
        
    service_str = str(raw_service).strip().lower()
    
    # Source 1 mappings
    if service_str in ("dev website", "branding", "landing page", "moustachir com", "com"):
        return "COM"
    # Source 3 mappings
    elif service_str in ("moustachir academy", "academy"):
        return "academy"
    elif service_str in ("moustachir consulting", "consulting"):
        return "consulting"
    elif service_str in ("moustachir rentabilité", "moustachir rentabilite", "rentabilité", "rentabilite"):
        return "rentabilite"
    elif service_str in ("idarati", "idarati"):
        return "idarati"
        
    return "consulting"

def normalize_sector(raw_sector: Any) -> str:
    """
    Strips 'activity-sectors.' prefix and maps to canonical activity sectors.
    """
    if raw_sector is None or str(raw_sector).strip() == "" or str(raw_sector).lower() == "nan":
        return "professional_services"
        
    sector_str = str(raw_sector).strip().lower()
    if sector_str.startswith("activity-sectors."):
        sector_str = sector_str.replace("activity-sectors.", "")
        
    valid_sectors = {
        "professional_services", "it_telecoms", "industry_manufacture",
        "construction_engineering", "health", "logistics_transport",
        "financial_services", "government_public"
    }
    
    if sector_str in valid_sectors:
        return sector_str
        
    return "professional_services"
