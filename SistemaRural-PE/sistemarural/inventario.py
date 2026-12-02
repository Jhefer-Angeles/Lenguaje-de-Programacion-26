"""Inventario de medicamentos: relación de COMPOSICIÓN.

El Inventario crea y guarda sus Medicamento; fuera del inventario un
medicamento no existe en el sistema (rombo negro en UML).
"""

import re

from .excepciones import ErrorInventario, ErrorValidacion
from .formato import LETRAS, MAX_NOMBRE


class Medicamento:
    def __init__(self, codigo, nombre, stock, stock_minimo):
        codigo = str(codigo).strip().upper()
        if not re.fullmatch(r"M\d{3}", codigo):
            raise ErrorValidacion("El código debe tener el formato M001.")
        nombre = " ".join(str(nombre).split())
        if not nombre:
            raise ErrorValidacion("El nombre del medicamento es obligatorio.")
        if not re.fullmatch(f"[{LETRAS} ]+", nombre):
            raise ErrorValidacion("El nombre del medicamento solo debe contener letras y espacios.")
        if len(nombre) > MAX_NOMBRE:
            raise ErrorValidacion(f"El nombre del medicamento no debe pasar de {MAX_NOMBRE} caracteres.")
        self.__codigo = codigo
        self.__nombre = nombre.capitalize()
        self.__stock = self._entero_positivo(stock, "El stock")
        self.__stock_minimo = self._entero_positivo(stock_minimo, "El stock mínimo")

    @staticmethod
    def _entero_positivo(valor, campo):
        # Si viene como texto, solo se aceptan dígitos (sin signos, puntos ni letras)
        if isinstance(valor, str) and not re.fullmatch(r"[0-9]+", valor.strip()):
            raise ErrorValidacion(f"{campo} solo debe contener números.")
        try:
            numero = int(valor)
        except (TypeError, ValueError):
            raise ErrorValidacion(f"{campo} debe ser un número entero.")
        if numero < 0:
            raise ErrorValidacion(f"{campo} no puede ser negativo.")
        return numero

    @property
    def codigo(self):
        return self.__codigo

    @property
    def nombre(self):
        return self.__nombre

    @property
    def stock(self):
        return self.__stock

    @property
    def stock_minimo(self):
        return self.__stock_minimo

    @property
    def en_alerta(self):
        return self.__stock <= self.__stock_minimo

    def descontar(self, cantidad):
        cantidad = self._entero_positivo(cantidad, "La cantidad")
        if cantidad == 0:
            raise ErrorValidacion("La cantidad debe ser mayor que cero.")
        if cantidad > self.__stock:
            raise ErrorInventario(
                f"Stock insuficiente de {self.__nombre}: quedan {self.__stock}.")
        self.__stock -= cantidad

    def reponer(self, cantidad):
        self.__stock += self._entero_positivo(cantidad, "La cantidad")

    def a_diccionario(self):
        return {"codigo": self.codigo, "nombre": self.nombre,
                "stock": self.stock, "stock_minimo": self.stock_minimo}


class Inventario:
    def __init__(self):
        self.__medicamentos = {}  # Diccionario: código -> Medicamento

    def agregar_medicamento(self, codigo, nombre, stock, stock_minimo):
        # Composición: el propio inventario crea el medicamento
        medicamento = Medicamento(codigo, nombre, stock, stock_minimo)
        if medicamento.codigo in self.__medicamentos:
            raise ErrorValidacion("Ya existe un medicamento con ese código.")
        self.__medicamentos[medicamento.codigo] = medicamento
        return medicamento

    def obtener(self, codigo):
        medicamento = self.__medicamentos.get(str(codigo).strip().upper())
        if medicamento is None:
            raise ErrorInventario("No existe un medicamento con ese código.")
        return medicamento

    @property
    def medicamentos(self):
        """Devuelve una tupla (copia inmutable) para proteger el diccionario."""
        return tuple(self.__medicamentos.values())

    def dispensar(self, codigo, cantidad, profesional):
        # Polimorfismo: cada tipo de personal responde a puede_recetar()
        if not profesional.puede_recetar():
            raise ErrorInventario(
                f"{profesional.cargo} no está autorizado para dispensar.")
        self.obtener(codigo).descontar(cantidad)

    def limpiar(self):
        self.__medicamentos.clear()
