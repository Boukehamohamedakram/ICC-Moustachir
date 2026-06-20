import pytest
from app.etl.transformers import clean_email, normalize_phone, normalize_salesman

def test_clean_email():
    # Valid emails
    email, valid = clean_email("TEST@moustachir.dz ")
    assert email == "test@moustachir.dz"
    assert valid is True

    # Invalid emails
    email, valid = clean_email("invalid-email")
    assert valid is False

    # Confirmed typo email
    email, valid = clean_email("test.user@gmail.om")
    assert email == "test.user@gmail.om"
    assert valid is False

    # Null value
    email, valid = clean_email(None)
    assert email == ""
    assert valid is False

def test_normalize_phone():
    # Handle "p:" prefix
    raw, norm = normalize_phone("p:+213556261210")
    assert norm == "+213556261210"

    # Prepend +213 for 9 digits
    raw, norm = normalize_phone("556261210")
    assert norm == "+213556261210"

    # Convert leading "0" to "+213" for 10 digits
    raw, norm = normalize_phone("0556261210")
    assert norm == "+213556261210"

    # Convert international 12-digit format starting with 213
    raw, norm = normalize_phone("213540439016")
    assert norm == "+213540439016"

    # Keep non-Algerian numbers
    raw, norm = normalize_phone("+33612345678")
    assert norm == "+33612345678"

    # Whitespace cleanup
    raw, norm = normalize_phone(" 05 56 26 12 10 ")
    assert norm == "+213556261210"

    # Null value
    raw, norm = normalize_phone(None)
    assert norm == ""

def test_normalize_salesman():
    mapping_dict = {
        "farid": "Farid",
        "TOURI Maroua": "Touri Maroua",
        "Touri maroua": "Touri Maroua",
        "Touri": "Touri Maroua",
        "dalal": "Dalel Moussaousaid",
        "Dalel": "Dalel Moussaousaid",
        "BAHNAS YOUNES": "Younes Bahnas"
    }

    # Match exact
    assert normalize_salesman("TOURI Maroua", mapping_dict) == "Touri Maroua"

    # Match case-insensitive
    assert normalize_salesman("touri", mapping_dict) == "Touri Maroua"

    # Match fallback for spelling variant
    assert normalize_salesman("dalal", mapping_dict) == "Dalel Moussaousaid"

    # Unmapped salesman -> Unassigned
    assert normalize_salesman("Unknown Person", mapping_dict) == "Unassigned"

    # Null salesman -> Unassigned
    assert normalize_salesman(None, mapping_dict) == "Unassigned"
