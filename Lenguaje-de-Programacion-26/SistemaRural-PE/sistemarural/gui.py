"""Interfaz gráfica con Tkinter: paradigma ORIENTADO A EVENTOS.

Cada componente tiene un listener (command= o bind) que llama a un
handler (método evento_...). Los handlers solo leen el formulario y
delegan en ServicioSalud; la lógica no está en la interfaz.
"""

import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from . import reportes
from .excepciones import ErrorSistemaRural
from .fabrica import FabricaPersonal
from .formato import (PERIODOS, autoformato_fecha, autoformato_hora, hora_12,
                      permite_celular, permite_dni, permite_codigo, permite_nombre, permite_numero)

# Especialidad sugerida según el cargo elegido (evento de selección)
ESPECIALIDAD_POR_CARGO = {"Médico": "Medicina general", "Obstetra": "Obstetricia",
                          "Enfermero": "Enfermería"}


class Aplicacion:
    def __init__(self, ventana, servicio):
        self.ventana = ventana
        self.servicio = servicio
        self.ventana.title("SistemaRural-PE | Centro de Salud Santa Rosa")
        self.ventana.geometry("900x620")
        # Listener del evento "cerrar ventana"
        self.ventana.protocol("WM_DELETE_WINDOW", self.evento_cerrar)
        self._construir_interfaz()
        self._ejecutar(self.servicio.repositorio.cargar, guardar=False)
        # Primera vez: catálogo de 15 medicamentos y datos de ejemplo
        nuevo_catalogo = self.servicio.cargar_catalogo_inicial()
        nuevos_datos = self._ejecutar(self.servicio.cargar_datos_de_ejemplo, guardar=False)
        if nuevo_catalogo or nuevos_datos:
            self.servicio.guardar()
        self._refrescar()

    # ======================== Utilidades comunes =========================
    def _ejecutar(self, accion, mensaje_ok=None, guardar=True):
        """Ejecuta una acción con manejo de errores y refresca la pantalla."""
        try:
            accion()
            if guardar:
                self.servicio.guardar()
        except ErrorSistemaRural as error:      # Error previsto: dato inválido
            messagebox.showwarning("Revise los datos", str(error))
            return False
        except Exception as error:              # Error no previsto
            messagebox.showerror("Error inesperado", f"Ocurrió un problema: {error}")
            return False
        self._refrescar()  # Una sola fuente de datos: se redibuja todo
        if mensaje_ok:
            messagebox.showinfo("Correcto", mensaje_ok)
        return True

    @staticmethod
    def _formulario(marco, campos):
        """Crea etiquetas y cajas de texto; devuelve las variables y entradas."""
        variables, entradas = {}, {}
        for fila, (clave, texto) in enumerate(campos):
            ttk.Label(marco, text=texto).grid(row=fila, column=0, sticky="w", padx=5, pady=3)
            variables[clave] = tk.StringVar()
            entradas[clave] = ttk.Entry(marco, textvariable=variables[clave])
            entradas[clave].grid(row=fila, column=1, sticky="ew", padx=5, pady=3)
        marco.columnconfigure(1, weight=1)
        return variables, entradas

    @staticmethod
    def _tabla(padre, columnas, alto=8):
        tabla = ttk.Treeview(padre, columns=[c for c, _ in columnas],
                             show="headings", height=alto)
        for posicion, (clave, titulo) in enumerate(columnas):
            tabla.heading(clave, text=titulo)
            tabla.column(clave, width=230 if posicion < 2 else 110)  # 2 primeras anchas
        tabla.pack(fill="both", expand=True, pady=6)
        return tabla

    @staticmethod
    def _limpiar(variables):
        for variable in variables.values():
            variable.set("")

    @staticmethod
    def _autoformato(variable, entrada, funcion):
        """Listener de teclado: coloca el separador mientras se escribe."""
        def handler(evento):
            if evento.keysym in ("BackSpace", "Delete", "Left", "Right", "Tab"):
                return
            variable.set(funcion(variable.get()))
            entrada.icursor("end")
        entrada.bind("<KeyRelease>", handler)

    def _restringir(self, entrada, regla):
        """Validación al teclear: si la regla devuelve False, la tecla no se escribe."""
        comando = (self.ventana.register(regla), "%P")  # %P = texto resultante
        entrada.config(validate="key", validatecommand=comando)

    def _colegiatura_elegida(self, combo):
        texto = combo.get().strip()
        return texto.split(" - ")[0] if texto else None

    def _seleccion(self, tabla, coleccion, aviso):
        seleccion = tabla.selection()
        if not seleccion:
            messagebox.showwarning("Seleccione", aviso)
            return None
        return coleccion[int(seleccion[0])]  # iid = posición en la lista

    # ========================= Construcción ==============================
    def _construir_interfaz(self):
        ttk.Label(self.ventana, text="SISTEMARURAL-PE",
                  font=("Times New Roman", 16, "bold")).pack(pady=(8, 0))
        ttk.Label(self.ventana,
                  text="Centro de Salud Rural Santa Rosa – Chugur, Cajamarca").pack()
        pestanas = ttk.Notebook(self.ventana)
        pestanas.pack(fill="both", expand=True, padx=10, pady=10)
        for texto, constructor in [("Pacientes", self._crear_pacientes),
                                   ("Personal", self._crear_personal),
                                   ("Citas", self._crear_citas),
                                   ("Inventario", self._crear_inventario),
                                   ("Reportes", self._crear_reportes)]:
            marco = ttk.Frame(pestanas, padding=8)
            pestanas.add(marco, text=texto)
            constructor(marco)

    def _crear_pacientes(self, padre):
        marco = ttk.LabelFrame(padre, text="Registrar paciente", padding=8)
        marco.pack(fill="x")
        self.v_paciente, entradas = self._formulario(marco, [
            ("nombres", "Nombres"),
            ("apellidos", "Apellidos"), ("dni", "DNI"),
            ("nacimiento", "Fecha de nacimiento"),
            ("telefono", "Celular")])
        # Validaciones al teclear: solo se aceptan caracteres permitidos
        self._restringir(entradas["nombres"], permite_nombre)
        self._restringir(entradas["apellidos"], permite_nombre)
        self._restringir(entradas["dni"], permite_dni)
        self._restringir(entradas["telefono"], permite_celular)
        # Evento de teclado: las barras de la fecha se colocan solas
        self._autoformato(self.v_paciente["nacimiento"], entradas["nacimiento"],
                          autoformato_fecha)
        # Evento FocusOut: valida el DNI al salir de la caja de texto
        entradas["dni"].bind("<FocusOut>", self.evento_validar_dni)
        self.aviso_dni = ttk.Label(marco, text="", foreground="#b00020")
        self.aviso_dni.grid(row=2, column=2, sticky="w")
        self.consentimiento = tk.BooleanVar()
        ttk.Checkbutton(marco, variable=self.consentimiento,
                        text="El paciente autoriza el uso de sus datos (Ley N.° 29733)"
                        ).grid(row=5, column=0, columnspan=2, sticky="w", pady=3)
        ttk.Button(marco, text="Registrar paciente",
                   command=self.evento_registrar_paciente).grid(row=6, column=0, columnspan=2)

        barra = ttk.Frame(padre)
        barra.pack(fill="x", pady=(8, 0))
        ttk.Label(barra, text="Buscar por nombre:").pack(side="left")
        self.busqueda = tk.StringVar()
        caja = ttk.Entry(barra, textvariable=self.busqueda)
        caja.pack(side="left", padx=6)
        caja.bind("<KeyRelease>", self.evento_buscar)  # Evento de teclado
        ttk.Button(barra, text="Eliminar seleccionado",
                   command=self.evento_eliminar_paciente).pack(side="right")

        self.tabla_pacientes = self._tabla(padre, [
            ("nombre", "Paciente"), ("dni", "DNI"), ("nac", "Nacimiento"),
            ("edad", "Edad"), ("tel", "Celular")])

    def _crear_personal(self, padre):
        marco = ttk.LabelFrame(padre, text="Registrar personal de salud", padding=8)
        marco.pack(fill="x")
        ttk.Label(marco, text="Cargo").grid(row=0, column=0, sticky="w", padx=5)
        self.cargo = ttk.Combobox(marco, state="readonly",
                                  values=FabricaPersonal.cargos_disponibles())
        self.cargo.grid(row=0, column=1, sticky="ew", padx=5, pady=3)
        sub = ttk.Frame(marco)
        sub.grid(row=1, column=0, columnspan=2, sticky="ew")
        self.v_personal, entradas = self._formulario(sub, [
            ("nombres", "Nombres"),
            ("apellidos", "Apellidos"),
            ("colegiatura", "N.° de colegiatura")])
        self._restringir(entradas["nombres"], permite_nombre)
        self._restringir(entradas["apellidos"], permite_nombre)
        marco.columnconfigure(1, weight=1)
        ttk.Button(marco, text="Registrar personal",
                   command=self.evento_registrar_personal).grid(row=2, column=0, columnspan=2,
                                                                pady=4)
        self.tabla_personal = self._tabla(padre, [
            ("cargo", "Cargo"), ("nombre", "Nombre"), ("coleg", "Colegiatura"),
            ("receta", "¿Puede recetar?"), ("desc", "Descripción")])

    def _crear_citas(self, padre):
        marco = ttk.LabelFrame(padre, text="Programar cita médica", padding=8)
        marco.pack(fill="x")
        self.v_cita, entradas = self._formulario(marco, [
            ("dni", "DNI del paciente"), ("fecha", "Fecha"),
            ("hora", "Hora"), ("especialidad", "Especialidad")])
        self._restringir(entradas["dni"], permite_dni)
        self._autoformato(self.v_cita["fecha"], entradas["fecha"], autoformato_fecha)
        self._autoformato(self.v_cita["hora"], entradas["hora"], autoformato_hora)
        # Hora de 12 horas: se elige AM o PM
        self.periodo = ttk.Combobox(marco, values=PERIODOS, state="readonly", width=5)
        self.periodo.set("AM")
        self.periodo.grid(row=2, column=2, padx=5)
        ttk.Label(marco, text="Profesional (opcional)").grid(row=4, column=0, sticky="w",
                                                              padx=5)
        self.profesional_cita = ttk.Combobox(marco, state="readonly")
        self.profesional_cita.grid(row=4, column=1, sticky="ew", padx=5, pady=3)
        # Evento de selección: sugiere la especialidad según el cargo
        self.profesional_cita.bind("<<ComboboxSelected>>", self.evento_elegir_profesional)
        ttk.Button(marco, text="Registrar cita",
                   command=self.evento_registrar_cita).grid(row=5, column=0, columnspan=2,
                                                            pady=4)
        self.tabla_citas = self._tabla(padre, [
            ("fecha", "Fecha y hora"), ("paciente", "Paciente"), ("prof", "Profesional"),
            ("esp", "Especialidad"), ("estado", "Estado")])
        self.tabla_citas.column("fecha", width=300)
        self.tabla_citas.column("paciente", width=190)
        botones = ttk.Frame(padre)
        botones.pack()
        ttk.Button(botones, text="Marcar como atendida",
                   command=self.evento_atender_cita).pack(side="left", padx=4)
        ttk.Button(botones, text="Cancelar cita",
                   command=self.evento_cancelar_cita).pack(side="left", padx=4)

    def _crear_inventario(self, padre):
        fila = ttk.Frame(padre)
        fila.pack(fill="x")
        alta = ttk.LabelFrame(fila, text="Registrar medicamento", padding=8)
        alta.pack(side="left", fill="both", expand=True, padx=(0, 4))
        self.v_medicamento, entradas = self._formulario(alta, [
            ("codigo", "Código"), ("nombre", "Nombre"),
            ("stock", "Stock"), ("minimo", "Stock mínim")])
        self._restringir(entradas["codigo"], permite_codigo)
        self._restringir(entradas["nombre"], permite_nombre)
        self._restringir(entradas["stock"], permite_numero)
        self._restringir(entradas["minimo"], permite_numero)
        ttk.Button(alta, text="Registrar", command=self.evento_registrar_medicamento
                   ).grid(row=4, column=0, columnspan=2, pady=4)

        salida = ttk.LabelFrame(fila, text="Dispensar medicamento", padding=8)
        salida.pack(side="left", fill="both", expand=True, padx=(4, 0))
        self.v_dispensar, entradas = self._formulario(salida, [
            ("codigo", "Código"), ("cantidad", "Cantidad")])
        self._restringir(entradas["codigo"], permite_codigo)
        self._restringir(entradas["cantidad"], permite_numero)
        ttk.Label(salida, text="Profesional").grid(row=2, column=0, sticky="w", padx=5)
        self.profesional_dispensa = ttk.Combobox(salida, state="readonly")
        self.profesional_dispensa.grid(row=2, column=1, sticky="ew", padx=5, pady=3)
        ttk.Button(salida, text="Dispensar", command=self.evento_dispensar
                   ).grid(row=3, column=0, columnspan=2, pady=4)

        self.tabla_inventario = self._tabla(padre, [
            ("codigo", "Código"), ("nombre", "Medicamento"), ("stock", "Stock"),
            ("estado", "Estado")])

    def _crear_reportes(self, padre):
        ttk.Label(padre, text="Resumen de atención (sin datos personales)",
                  font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=4)
        self.texto_reporte = ttk.Label(padre, text="", justify="left",
                                       font=("Consolas", 10))
        self.texto_reporte.pack(anchor="w", pady=4)
        ttk.Button(padre, text="Actualizar reporte",
                   command=self._refrescar).pack(anchor="w")

    # ============================ Handlers ===============================
    def evento_validar_dni(self, _evento=None):
        dni = self.v_paciente["dni"].get().strip()
        valido = dni == "" or (dni.isdigit() and len(dni) == 8)
        self.aviso_dni.config(text="" if valido else "Faltan dígitos (son 8)")

    def evento_registrar_paciente(self):
        v = self.v_paciente
        ok = self._ejecutar(lambda: self.servicio.registrar_paciente(
            v["nombres"].get(), v["apellidos"].get(), v["dni"].get(),
            v["nacimiento"].get(), v["telefono"].get(), self.consentimiento.get()),
            "Se registró correctamente al paciente.")
        if ok:
            self._limpiar(v)
            self.consentimiento.set(False)

    def evento_buscar(self, _evento=None):
        encontrados = reportes.buscar_pacientes(self.servicio.repositorio.pacientes,
                                                self.busqueda.get())
        self._mostrar_pacientes(encontrados)

    def evento_eliminar_paciente(self):
        pacientes = self.servicio.repositorio.pacientes
        paciente = self._seleccion(self.tabla_pacientes, pacientes,
                                   "Seleccione un paciente de la tabla.")
        if paciente and messagebox.askyesno("Confirmar",
                                            f"¿Eliminar a {paciente.nombre_completo()}?"):
            self._ejecutar(lambda: self.servicio.eliminar_paciente(paciente),
                           "Paciente eliminado.")

    def evento_registrar_personal(self):
        v = self.v_personal
        ok = self._ejecutar(lambda: self.servicio.registrar_personal(
            self.cargo.get(), v["nombres"].get(), v["apellidos"].get(),
            v["colegiatura"].get()), "Se registró correctamente al profesional.")
        if ok:
            self._limpiar(v)

    def evento_elegir_profesional(self, _evento=None):
        colegiatura = self._colegiatura_elegida(self.profesional_cita)
        profesional = self.servicio.obtener_profesional(colegiatura)
        self.v_cita["especialidad"].set(ESPECIALIDAD_POR_CARGO.get(profesional.cargo, ""))

    def evento_registrar_cita(self):
        v = self.v_cita
        ok = self._ejecutar(lambda: self.servicio.registrar_cita(
            v["dni"].get(), v["fecha"].get(), v["hora"].get(), v["especialidad"].get(),
            self._colegiatura_elegida(self.profesional_cita), self.periodo.get()),
            "Se registró correctamente la cita.")
        if ok:
            self._limpiar(v)
            self.profesional_cita.set("")

    def evento_atender_cita(self):
        cita = self._seleccion(self.tabla_citas, self.servicio.repositorio.citas,
                               "Seleccione una cita de la tabla.")
        if cita:
            self._ejecutar(lambda: self.servicio.atender_cita(cita),
                           "Cita marcada como atendida.")

    def evento_cancelar_cita(self):
        cita = self._seleccion(self.tabla_citas, self.servicio.repositorio.citas,
                               "Seleccione una cita de la tabla.")
        if cita and messagebox.askyesno("Confirmar", "¿Cancelar la cita seleccionada?"):
            self._ejecutar(lambda: self.servicio.cancelar_cita(cita), "Cita cancelada.")

    def evento_registrar_medicamento(self):
        v = self.v_medicamento
        ok = self._ejecutar(lambda: self.servicio.registrar_medicamento(
            v["codigo"].get(), v["nombre"].get(), v["stock"].get(), v["minimo"].get()),
            "Medicamento registrado.")
        if ok:
            self._limpiar(v)

    def evento_dispensar(self):
        v = self.v_dispensar
        colegiatura = self._colegiatura_elegida(self.profesional_dispensa)
        if not colegiatura:
            messagebox.showwarning("Revise los datos", "Elija el profesional que receta.")
            return
        ok = self._ejecutar(lambda: self.servicio.dispensar(
            v["codigo"].get(), v["cantidad"].get(), colegiatura),
            "Medicamento dispensado.")
        if ok:
            self._limpiar(v)

    def evento_cerrar(self):
        if messagebox.askokcancel("Salir", "¿Desea guardar y cerrar el sistema?"):
            self._ejecutar(lambda: None, guardar=True)
            self.ventana.destroy()

    # ================= Refresco de la vista (una sola fuente) ===========
    def _refrescar(self):
        repo = self.servicio.repositorio
        self._mostrar_pacientes(repo.pacientes)

        self._llenar(self.tabla_personal, [
            (p.cargo, p.nombre_completo(), p.colegiatura,
             "Sí" if p.puede_recetar() else "No", p.descripcion())
            for p in repo.personal])
        opciones = [f"{p.colegiatura} - {p.cargo} {p.nombre_completo()}"
                    for p in repo.personal]
        self.profesional_cita["values"] = opciones
        self.profesional_dispensa["values"] = opciones

        self._llenar(self.tabla_citas, [
            (reportes.formatear_fecha(c.fecha_hora), c.paciente.nombre_completo(),
             c.profesional.nombre_completo() if c.profesional else "Por asignar",
             c.especialidad, c.estado)
            for c in repo.citas])

        self._llenar(self.tabla_inventario,
                     reportes.resumen_inventario(repo.inventario.medicamentos))
        self._mostrar_reporte()

    def _mostrar_pacientes(self, pacientes):
        todos = self.servicio.repositorio.pacientes
        self.tabla_pacientes.delete(*self.tabla_pacientes.get_children())
        for p in pacientes:
            self.tabla_pacientes.insert(
                "", "end", iid=str(todos.index(p)),
                values=(p.nombre_completo(), p.dni, p.fecha_nacimiento,
                        f"{p.edad} años", p.telefono or "No registrado"))

    @staticmethod
    def _llenar(tabla, filas):
        tabla.delete(*tabla.get_children())
        for indice, fila in enumerate(filas):
            tabla.insert("", "end", iid=str(indice), values=fila)

    def _mostrar_reporte(self):
        repo = self.servicio.repositorio
        r = reportes.generar_resumen(repo.pacientes, repo.citas,
                                     repo.inventario.medicamentos)
        cola = reportes.cola_de_atencion(repo.citas, date.today())
        turnos = "\n".join(f"   {i}. {hora_12(c.fecha_hora)}  {c.paciente.nombres}"
                           for i, c in enumerate(cola, start=1)) or "   (sin citas hoy)"
        self.texto_reporte.config(text=(
            f"Pacientes registrados : {r.pacientes}\n"
            f"Edad promedio         : {r.edad_promedio} años\n"
            f"Citas totales         : {r.citas_totales}\n"
            f"  Programadas         : {r.programadas}\n"
            f"  Atendidas           : {r.atendidas}\n"
            f"  Canceladas          : {r.canceladas}\n"
            f"Especialidades        : {', '.join(r.especialidades) or '-'}\n"
            f"Medicamentos a reponer: {', '.join(r.por_reponer) or 'ninguno'}\n\n"
            f"Cola de atención de hoy:\n{turnos}"))
