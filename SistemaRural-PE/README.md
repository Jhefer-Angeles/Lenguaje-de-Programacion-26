# SistemaRural-PE

Módulo de gestión para el Centro de Salud Rural Santa Rosa (Chugur, Cajamarca):
registro de pacientes y personal de salud, citas médicas, inventario de
medicamentos y reportes de atención.

Curso: Lenguajes de Programación (UAIN1288P) – Grupo 2.

## Paradigmas integrados:

| Paradigma | Dónde está |
|---|---|
| Orientado a objetos | `persona.py`, `paciente.py`, `personal.py`, `cita.py`, `inventario.py` |
| Funcional | `reportes.py` (map, filter, reduce, lambda, list comprehension) |
| Orientado a eventos | `gui.py` (Tkinter: command, bind, protocol) |

Patrones de diseño: **Singleton** (`repositorio.py`) y **Factory** (`fabrica.py`).

## Funciones destacadas:

- La fecha se escribe solo con números: las barras se colocan solas (`15122026` → `15/12/2026`).
- La hora de las citas es de 12 horas: se escribe `0930` (→ `09:30`) y se elige **AM** o **PM**.
- La primera vez se carga un catálogo de **15 medicamentos básicos** (`catalogo.py`).
- También se cargan datos de ejemplo ficticios (`datos_ejemplo.py`): **20 pacientes**, **15 profesionales** (6 médicos, 5 enfermeros, 4 obstetras) y **20 citas** desde mañana.

## Estructura:

```
SistemaRural-PE/
├── main.py                 # Abre la interfaz gráfica
├── requirements.txt        # Dependencias (pytest)
├── sistemarural/           # Paquete con un módulo por responsabilidad
│   ├── excepciones.py
│   ├── persona.py  paciente.py  personal.py  cita.py  inventario.py
│   ├── fabrica.py  repositorio.py
│   ├── servicio.py  reportes.py  formato.py  catalogo.py
│   └── gui.py
└── tests/                  # 100 pruebas con pytest: 20 por pestaña
    ├── test_pacientes.py   (20)
    ├── test_personal.py    (20)
    ├── test_citas.py       (20)
    ├── test_inventario.py  (20)
    └── test_reportes.py    (20)
```

## Cómo se ejecutar:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt

python main.py              # Interfaz gráfica
python -m pytest -v         # Pruebas automatizadas
```

## Protección de datos personales (Ley N.° 29733)

- No se registra a un paciente sin su consentimiento.
- El DNI se guarda solo como hash SHA-256 y se muestra enmascarado (`******78`).
- Los reportes muestran únicamente cifras agregadas.
- El archivo de datos (`datos_sistemarural.json`) está excluido de Git.
