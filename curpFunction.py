import re
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


# ---------------------------------------------------------------------------
# Función de cálculo de CURP (misma lógica corregida de las conversaciones anteriores)
# ---------------------------------------------------------------------------
def calculate_CURP(name, birth_date, gender, birth_state="NE"):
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

    def first_internal_vowel(text):
        vowels = "AEIOU"
        for ch in text[1:]:
            if ch in vowels:
                return ch
        return "X"

    def first_internal_consonant(text):
        consonants = "BCDFGHJKLMNPQRSTVWXYZ"
        for ch in text[1:]:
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
        raise ValueError("La fecha debe ser YYYY-MM-DD, DD/MM/YYYY o un objeto datetime")

    parts = normalize(name).split()
    if not parts:
        raise ValueError("El nombre no puede estar vacío")

    first_surname = parts[0]
    second_surname = parts[1] if len(parts) > 1 else ""
    given_names = parts[2:] if len(parts) > 2 else ([parts[1]] if len(parts) > 1 else [])
    if not given_names and len(parts) <= 1:
        raise ValueError("Debes capturar apellido(s) y al menos un nombre")

    prefix = (
        first_letter(first_surname)
        + first_internal_vowel(first_surname)
        + first_letter(second_surname or first_surname)
        + first_letter(given_names[0] if given_names else first_surname)
    )

    birth = get_birth_date(birth_date).strftime("%y%m%d")

    gender_value = (gender or "").upper()
    if gender_value in {"H", "HOMBRE", "MASCULINO", "MALE"}:
        gender_code = "H"
    elif gender_value in {"M", "MUJER", "FEMENINO", "FEMALE"}:
        gender_code = "M"
    else:
        gender_code = "X"

    state_code = (birth_state or "NE").upper()
    if len(state_code) != 2:
        raise ValueError("El estado debe ser un código de 2 letras (ej. 'JC' para Jalisco)")

    consonant_block = ""
    for candidate in [first_surname, second_surname, given_names[0] if given_names else ""]:
        consonant_block += first_internal_consonant(candidate)
        if len(consonant_block) == 3:
            break
    consonant_block = consonant_block.ljust(3, "X")

    base17 = prefix + birth + gender_code + state_code + consonant_block + "0"

    values = {str(i): i for i in range(10)}
    letter_order = "ABCDEFGHIJKLMN" + "Ñ" + "OPQRSTUVWXYZ"
    for index, char in enumerate(letter_order, start=10):
        values[char] = index

    weights = [18, 17, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2]
    total = sum(values.get(ch, 0) * weight for ch, weight in zip(base17, weights))
    check_digit = (10 - (total % 10)) % 10

    return base17 + str(check_digit)


# ---------------------------------------------------------------------------
# Catálogo abreviado de códigos de estado (RENAPO). Puedes ampliarlo si lo necesitas.
# ---------------------------------------------------------------------------
ESTADOS = {
    "Aguascalientes": "AS", "Baja California": "BC", "Baja California Sur": "BS",
    "Campeche": "CC", "Coahuila": "CL", "Colima": "CM", "Chiapas": "CS",
    "Chihuahua": "CH", "Ciudad de México": "DF", "Durango": "DG",
    "Guanajuato": "GT", "Guerrero": "GR", "Hidalgo": "HG", "Jalisco": "JC",
    "México": "MC", "Michoacán": "MN", "Morelos": "MS", "Nayarit": "NT",
    "Nuevo León": "NL", "Oaxaca": "OC", "Puebla": "PL", "Querétaro": "QT",
    "Quintana Roo": "QR", "San Luis Potosí": "SP", "Sinaloa": "SL",
    "Sonora": "SR", "Tabasco": "TC", "Tamaulipas": "TS", "Tlaxcala": "TL",
    "Veracruz": "VZ", "Yucatán": "YN", "Zacatecas": "ZS",
    "Nacido en el extranjero": "NE",
}


# ---------------------------------------------------------------------------
# Interfaz gráfica
# ---------------------------------------------------------------------------
class CurpApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Calculadora de CURP")
        self.geometry("460x430")
        self.resizable(False, False)
        self.configure(padx=20, pady=20)

        self._build_form()

    def _build_form(self):
        tk.Label(self, text="Calculadora de CURP (estimado)",
                font=("Segoe UI", 14, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(0, 15), sticky="w")

        # Nombre completo
        tk.Label(self, text="Nombre completo").grid(row=1, column=0, sticky="w", pady=5)
        self.entry_name = tk.Entry(self, width=32)
        self.entry_name.grid(row=1, column=1, pady=5)
        self.entry_name.insert(0, "Apellido Paterno Apellido Materno Nombre(s)")
        self.entry_name.bind("<FocusIn>", self._clear_placeholder)

        # Fecha de nacimiento
        tk.Label(self, text="Fecha de nacimiento").grid(row=2, column=0, sticky="w", pady=5)
        self.entry_date = tk.Entry(self, width=32)
        self.entry_date.grid(row=2, column=1, pady=5)
        self.entry_date.insert(0, "AAAA-MM-DD")
        self.entry_date.bind("<FocusIn>", self._clear_placeholder)

        # Sexo
        tk.Label(self, text="Sexo").grid(row=3, column=0, sticky="w", pady=5)
        self.combo_gender = ttk.Combobox(
            self, width=29, state="readonly",
            values=["Hombre", "Mujer"]
        )
        self.combo_gender.current(0)
        self.combo_gender.grid(row=3, column=1, pady=5)

        # Estado de nacimiento
        tk.Label(self, text="Estado de nacimiento").grid(row=4, column=0, sticky="w", pady=5)
        self.combo_state = ttk.Combobox(
            self, width=29, state="readonly",
            values=list(ESTADOS.keys())
        )
        self.combo_state.current(len(ESTADOS) - 1)  # "Nacido en el extranjero" por default
        self.combo_state.grid(row=4, column=1, pady=5)

        # Botón calcular
        tk.Button(self, text="Calcular CURP", command=self._on_calculate,
                bg="#2f6fed", fg="white", relief="flat",
                padx=10, pady=6).grid(row=5, column=0, columnspan=2, pady=20)

        # Resultado
        tk.Label(self, text="CURP estimado:", font=("Segoe UI", 10, "bold")).grid(
            row=6, column=0, sticky="w")
        self.result_var = tk.StringVar(value="—")
        result_entry = tk.Entry(self, textvariable=self.result_var,
                                font=("Consolas", 13, "bold"),
                                justify="center", state="readonly", width=25)
        result_entry.grid(row=7, column=0, columnspan=2, pady=(5, 15))

        tk.Button(self, text="Copiar", command=self._copy_result).grid(
            row=8, column=0, columnspan=2)

        tk.Label(
            self,
            text=("Nota: la homoclave (posición 17) no se puede calcular\n"
                "con una fórmula; RENAPO la asigna. Este resultado es\n"
                "solo una estimación, no un CURP oficial verificado."),
            font=("Segoe UI", 8), fg="gray", justify="left"
        ).grid(row=9, column=0, columnspan=2, sticky="w", pady=(10, 0))

    def _clear_placeholder(self, event):
        widget = event.widget
        placeholders = ("Apellido Paterno Apellido Materno Nombre(s)", "AAAA-MM-DD")
        if widget.get() in placeholders:
            widget.delete(0, tk.END)

    def _on_calculate(self):
        name = self.entry_name.get().strip()
        date_text = self.entry_date.get().strip()
        gender = self.combo_gender.get()
        state_name = self.combo_state.get()
        state_code = ESTADOS.get(state_name, "NE")

        try:
            curp = calculate_CURP(name, date_text, gender, state_code)
        except ValueError as exc:
            messagebox.showerror("Error", str(exc))
            return
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Error inesperado", str(exc))
            return

        self.result_var.set(curp)

    def _copy_result(self):
        curp = self.result_var.get()
        if curp and curp != "—":
            self.clipboard_clear()
            self.clipboard_append(curp)
            messagebox.showinfo("Copiado", "CURP copiado al portapapeles.")


if __name__ == "__main__":
    app = CurpApp()
    app.mainloop()