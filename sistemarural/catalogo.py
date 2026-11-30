"""Catálogo inicial: 15 medicamentos básicos de un establecimiento I-1/I-2.

Tupla de tuplas (inmutable): (código, nombre, stock, stock mínimo).
Se carga solo la primera vez, cuando el inventario está vacío.
"""

MEDICAMENTOS_INICIALES = (
    ("M001", "Paracetamol 500 mg tableta", 300, 100),
    ("M002", "Ibuprofeno 400 mg tableta", 200, 80),
    ("M003", "Amoxicilina 500 mg cápsula", 150, 60),
    ("M004", "Metronidazol 500 mg tableta", 90, 40),
    ("M005", "Sales de rehidratación oral sobre", 120, 50),
    ("M006", "Sulfato ferroso 300 mg tableta", 180, 70),
    ("M007", "Ácido fólico 0,5 mg tableta", 160, 60),
    ("M008", "Clorfenamina 4 mg tableta", 100, 40),
    ("M009", "Omeprazol 20 mg cápsula", 110, 40),
    ("M010", "Albendazol 400 mg tableta", 70, 30),
    ("M011", "Cotrimoxazol 800/160 mg tableta", 60, 30),
    ("M012", "Salbutamol 100 mcg inhalador", 25, 10),
    ("M013", "Enalapril 10 mg tableta", 90, 30),
    ("M014", "Metformina 850 mg tableta", 120, 40),
    ("M015", "Diclofenaco 75 mg/3 ml ampolla", 40, 15),
)
