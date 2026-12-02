"""Catálogo inicial: 15 medicamentos básicos de un establecimiento I-1/I-2.

Tupla de tuplas (inmutable): (código, nombre, stock, stock mínimo).
Se carga solo la primera vez, cuando el inventario está vacío.
"""

MEDICAMENTOS_INICIALES = (
    ("M001", "Paracetamol tableta", 300, 100),
    ("M002", "Ibuprofeno tableta", 200, 80),
    ("M003", "Amoxicilina cápsula", 150, 60),
    ("M004", "Metronidazol tableta", 90, 40),
    ("M005", "Sales de rehidratación oral", 120, 50),
    ("M006", "Sulfato ferroso tableta", 180, 70),
    ("M007", "Ácido fólico tableta", 160, 60),
    ("M008", "Clorfenamina tableta", 100, 40),
    ("M009", "Omeprazol cápsula", 110, 40),
    ("M010", "Albendazol tableta", 70, 30),
    ("M011", "Cotrimoxazol tableta", 60, 30),
    ("M012", "Salbutamol inhalador", 25, 10),
    ("M013", "Enalapril tableta", 90, 30),
    ("M014", "Metformina tableta", 120, 40),
    ("M015", "Diclofenaco ampolla", 40, 15),
)
