# SistemaRural-PE

Módulo de gestión para el **Centro de Salud Rural Santa Rosa** (Chugur, Cajamarca):
registro de pacientes y personal de salud, citas médicas, inventario de
medicamentos y reportes de atención.

Curso: Lenguajes de Programación (UAIN1288P) – Grupo 2.

## Paradigmas integrados

| Paradigma | Dónde está |
|---|---|
| Orientado a objetos | `persona.py`, `paciente.py`, `personal.py`, `cita.py`, `inventario.py` |
| Funcional | `reportes.py` (map, filter, reduce, lambda, list comprehension) |
| Orientado a eventos | `gui.py` (Tkinter: command, bind, protocol) |

Patrones de diseño: **Singleton** (`repositorio.py`) y **Factory** (`fabrica.py`).

## Estructura

```
SistemaRural-PE/
├── main.py                 # Abre la interfaz gráfica
├── requirements.txt        # Dependencias (pytest)
├── sistemarural/           # Paquete con un módulo por responsabilidad
│   ├── excepciones.py
│   ├── persona.py  paciente.py  personal.py  cita.py  inventario.py
│   ├── fabrica.py  repositorio.py
│   ├── servicio.py  reportes.py
│   └── gui.py
└── tests/                  # Pruebas automatizadas con pytest
```

## Cómo ejecutar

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
