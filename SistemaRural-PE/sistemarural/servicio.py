"""ServicioSalud: reglas de negocio del establecimiento.

Relación de AGREGACIÓN con Repositorio: el servicio recibe el
repositorio desde fuera (no lo crea). Así se puede probar con otro
repositorio y la interfaz no toca los datos directamente (principio D).
"""

from datetime import date, timedelta

from . import datos_ejemplo
from .catalogo import MEDICAMENTOS_INICIALES
from .cita import Cita
from .excepciones import ErrorValidacion
from .fabrica import FabricaPersonal
from .paciente import Paciente


class ServicioSalud:
    def __init__(self, repositorio):
        self.__repositorio = repositorio

    @property
    def repositorio(self):
        return self.__repositorio

    # ----------------------------- Pacientes -----------------------------
    def registrar_paciente(self, nombres, apellidos, dni, fecha_nacimiento,
                           telefono="", consentimiento=False):
        if self._buscar_paciente(dni) is not None:
            raise ErrorValidacion("El paciente ya está registrado.")
        paciente = Paciente(nombres, apellidos, dni, fecha_nacimiento,
                            telefono, consentimiento)
        self.__repositorio.pacientes.append(paciente)
        return paciente

    def obtener_paciente(self, dni):
        paciente = self._buscar_paciente(dni)
        if paciente is None:
            raise ErrorValidacion("No se encontró un paciente con ese DNI.")
        return paciente

    def actualizar_telefono(self, dni, telefono):
        self.obtener_paciente(dni).telefono = telefono

    def eliminar_paciente(self, paciente):
        tiene_pendientes = any(c.paciente is paciente and c.estado == Cita.PROGRAMADA
                               for c in self.__repositorio.citas)
        if tiene_pendientes:
            raise ErrorValidacion("El paciente tiene citas programadas; cancélelas primero.")
        self.__repositorio.pacientes.remove(paciente)
        # Se eliminan también sus citas: sin paciente no tienen sentido
        self.__repositorio.citas[:] = [c for c in self.__repositorio.citas
                                       if c.paciente is not paciente]

    def _buscar_paciente(self, dni):
        return next((p for p in self.__repositorio.pacientes if p.coincide_dni(dni)),
                    None)

    # ------------------------------ Personal -----------------------------
    def registrar_personal(self, cargo, nombres, apellidos, colegiatura):
        if any(p.colegiatura == str(colegiatura).strip()
               for p in self.__repositorio.personal):
            raise ErrorValidacion("Ya existe personal con esa colegiatura.")
        profesional = FabricaPersonal.crear(cargo, nombres, apellidos, colegiatura)
        self.__repositorio.personal.append(profesional)
        return profesional

    def obtener_profesional(self, colegiatura):
        profesional = next((p for p in self.__repositorio.personal
                            if p.colegiatura == str(colegiatura).strip()), None)
        if profesional is None:
            raise ErrorValidacion("No se encontró al profesional.")
        return profesional

    # ------------------------------- Citas -------------------------------
    def registrar_cita(self, dni, fecha, hora, especialidad, colegiatura=None,
                       periodo=None):
        paciente = self.obtener_paciente(dni)
        profesional = self.obtener_profesional(colegiatura) if colegiatura else None
        cita = Cita(paciente, fecha, hora, especialidad, profesional, periodo)
        self._verificar_choque(cita)
        self.__repositorio.citas.append(cita)
        self.__repositorio.ordenar_citas()  # Siempre ordenadas por fecha y hora
        return cita

    def _verificar_choque(self, nueva):
        for cita in self.__repositorio.citas:
            if cita.estado != Cita.PROGRAMADA or cita.fecha_hora != nueva.fecha_hora:
                continue
            if cita.paciente is nueva.paciente:
                raise ErrorValidacion("El paciente ya tiene una cita a esa hora.")
            if nueva.profesional is not None and cita.profesional is nueva.profesional:
                raise ErrorValidacion("El profesional ya tiene una cita a esa hora.")

    def atender_cita(self, cita):
        cita.atender()

    def cancelar_cita(self, cita):
        cita.cancelar()

    # ----------------------------- Inventario ----------------------------
    def registrar_medicamento(self, codigo, nombre, stock, stock_minimo):
        return self.__repositorio.inventario.agregar_medicamento(
            codigo, nombre, stock, stock_minimo)

    def cargar_catalogo_inicial(self):
        """Carga los 15 medicamentos básicos si el inventario está vacío."""
        inventario = self.__repositorio.inventario
        if inventario.medicamentos:
            return 0
        for codigo, nombre, stock, minimo in MEDICAMENTOS_INICIALES:
            inventario.agregar_medicamento(codigo, nombre, stock, minimo)
        return len(MEDICAMENTOS_INICIALES)

    def dispensar(self, codigo, cantidad, colegiatura):
        profesional = self.obtener_profesional(colegiatura)
        self.__repositorio.inventario.dispensar(codigo, cantidad, profesional)

    # --------------------------- Datos de ejemplo --------------------------
    def cargar_datos_de_ejemplo(self):
        """Carga 20 pacientes, 15 profesionales y 20 citas si el sistema está vacío."""
        repo = self.__repositorio
        if repo.pacientes or repo.personal:
            return False
        for nombres, apellidos, dni, nacimiento, celular in datos_ejemplo.PACIENTES:
            self.registrar_paciente(nombres, apellidos, dni, nacimiento, celular, True)
        for cargo, nombres, apellidos, colegiatura in datos_ejemplo.PERSONAL:
            self.registrar_personal(cargo, nombres, apellidos, colegiatura)
        for dias, hora, periodo, dni, especialidad, coleg in datos_ejemplo.CITAS:
            fecha = (date.today() + timedelta(days=dias)).strftime("%d/%m/%Y")
            self.registrar_cita(dni, fecha, hora, especialidad, coleg, periodo)
        return True

    # ---------------------------- Persistencia ---------------------------
    def guardar(self):
        self.__repositorio.guardar()
