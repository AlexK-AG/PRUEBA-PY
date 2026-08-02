import re
from datetime import datetime


def calculate_CURP(name, birth_date, gender):
    
        accent_map = str.maketrans({
        "Á": "A", "É": "E", "Í": "I", "Ó": "O", "Ú": "U", "Ü": "U",
        "À": "A", "È": "E", "Ì": "I", "Ò": "O", "Ù": "U",
        "Ä": "A", "Ë": "E", "Ï": "I", "Ö": "O",
        "Ã": "A", "Õ": "O", "Â": "A", "Ê": "E", "Î": "I", "Ô": "O", "Û": "U",
        "Ñ": "N"
    })

def normalize(text):
    text = (text or "").upper().strip().translate(accent_map)
    text = re.sub(r"[^A-Z0-9]+", " ", text)
    return " ".join(text.split())

def first_letter(text):
    return text[0] if text else "X"

def first_vowel(text):
    vowels = "AEIOU"
    for ch in text:
        if ch in vowels:
            return ch
    return "X"

def first_consonant(text):
    consonants = "BCDFGHJKLMNPQRSTVWXYZ"
    for ch in text:
        if ch in consonants:
            return ch
    return "X"

    def get_birth_date(value):
        if isinstance(value, datetime):
            return value
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d"):
            try:
                return datetime.strptime(value, fmt)
            except ValueError:
                continue
        raise ValueError("birth_date must be YYYY-MM-DD, DD/MM/YYYY or a datetime object")

    parts = normalize(name).split()
    if not parts:
        raise ValueError("name cannot be empty")

    first_surname = parts[0]
    second_surname = parts[1] if len(parts) > 1 else ""
    given_names = parts[2:] if len(parts) > 2 else ([parts[1]] if len(parts) > 1 else [])

    prefix = (
        first_letter(first_surname)
        + first_vowel(first_surname)
        + first_letter(second_surname or first_surname)
        + first_letter(given_names[0] if given_names else first_surname)
    )

    birth = get_birth_date(birth_date).strftime("%y%m%d")

    gender_value = (gender or "").upper()
    if gender_value in {"H", "MASCULINO", "MALE", "M"}:
        gender_code = "H"
    elif gender_value in {"F", "FEMENINO", "FEMALE"}:
        gender_code = "M"
    else:
        gender_code = "X"

    state_code = "XX"

    consonant_block = ""
    for candidate in [first_surname, second_surname, given_names[0] if given_names else ""]:
        consonant_block += first_consonant(candidate)
        if len(consonant_block) == 3:
            break
    consonant_block = consonant_block.ljust(3, "X")

    base = prefix + birth + gender_code + state_code + consonant_block

    values = {str(i): i for i in range(10)}
    for index, char in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ", start=10):
        values[char] = index
    values["Ñ"] = 24

    weights = [18, 17, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2]
    total = sum(values.get(ch, 0) * weight for ch, weight in zip(base, weights))
    check_digit = (10 - (total % 10)) % 10

    return base + str(check_digit) + "0"