# src/config_dialog.py
import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import random

class ComercioConfig:
    def __init__(self, nombre, x, y, tiempo_preparacion=10):
        self.nombre = nombre
        self.x = x
        self.y = y
        self.tiempo_preparacion = tiempo_preparacion

class ClienteConfig:
    def __init__(self, nombre, x, y, radio_max=15):
        self.nombre = nombre
        self.x = x
        self.y = y
        self.radio_max = radio_max

class RepartidorConfig:
    def __init__(self, nombre, x, y, max_pedidos=2, velocidad=2):
        self.nombre = nombre
        self.x = x
        self.y = y
        self.max_pedidos = max_pedidos
        self.velocidad = velocidad

class ConstanteTemporal:
    def __init__(self, nombre, valor, duracion, activo=True):
        self.nombre = nombre
        self.valor = valor
        self.duracion = duracion
        self.activo = activo
        self.tiempo_restante = duracion if activo else 0

class VentanaConfiguracion:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Configuración de Simulación - Sistema de Entregas")
        self.root.geometry("1300x800")

        self.comercios = []
        self.clientes = []
        self.repartidores = []
        self.constantes = []

        self.vars_comercios = {}
        self.vars_clientes = {}
        self.vars_repartidores = {}
        self.vars_constantes = {}

        # Variables globales
        self.var_radio_max_default = tk.IntVar(value=15)
        self.var_max_pedidos_default = tk.IntVar(value=2)
        self.var_tiempo_preparacion_default = tk.IntVar(value=10)
        self.var_velocidad_default = tk.IntVar(value=2)

        self._crear_widgets()
        # self._cargar_ejemplo()  <-- COMENTAR O ELIMINAR ESTA LÍNEA

    def _crear_widgets(self):
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Pestañas
        frame_comercios = ttk.Frame(notebook)
        notebook.add(frame_comercios, text="Comercios")
        self._crear_pestana_comercios(frame_comercios)

        frame_clientes = ttk.Frame(notebook)
        notebook.add(frame_clientes, text="Clientes")
        self._crear_pestana_clientes(frame_clientes)

        frame_repartidores = ttk.Frame(notebook)
        notebook.add(frame_repartidores, text="Repartidores")
        self._crear_pestana_repartidores(frame_repartidores)

        frame_constantes = ttk.Frame(notebook)
        notebook.add(frame_constantes, text="Constantes Temporales")
        self._crear_pestana_constantes(frame_constantes)

        # Configuración global
        frame_global = ttk.LabelFrame(self.root, text="Configuración Global", padding="10")
        frame_global.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(frame_global, text="Radio máx cliente (default):").grid(row=0, column=0)
        ttk.Label(frame_global, textvariable=self.var_radio_max_default, width=5).grid(row=0, column=1)
        ttk.Scale(frame_global, from_=5, to=50, variable=self.var_radio_max_default,
                 orient=tk.HORIZONTAL).grid(row=0, column=2, padx=5)

        ttk.Label(frame_global, text="Máx pedidos repartidor (default):").grid(row=0, column=3, padx=(20,0))
        ttk.Label(frame_global, textvariable=self.var_max_pedidos_default, width=5).grid(row=0, column=4)
        ttk.Scale(frame_global, from_=1, to=5, variable=self.var_max_pedidos_default,
                 orient=tk.HORIZONTAL).grid(row=0, column=5, padx=5)

        ttk.Label(frame_global, text="Tiempo prep. (default):").grid(row=1, column=0, pady=5)
        ttk.Label(frame_global, textvariable=self.var_tiempo_preparacion_default, width=5).grid(row=1, column=1)
        ttk.Scale(frame_global, from_=1, to=30, variable=self.var_tiempo_preparacion_default,
                 orient=tk.HORIZONTAL).grid(row=1, column=2, padx=5)

        ttk.Label(frame_global, text="Velocidad (default):").grid(row=1, column=3, padx=(20,0))
        ttk.Label(frame_global, textvariable=self.var_velocidad_default, width=5).grid(row=1, column=4)
        ttk.Scale(frame_global, from_=1, to=5, variable=self.var_velocidad_default,
                 orient=tk.HORIZONTAL).grid(row=1, column=5, padx=5)

        # Botones
        frame_botones = ttk.Frame(self.root)
        frame_botones.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(frame_botones, text="Cargar Ejemplo",
                  command=self._cargar_ejemplo).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Guardar Configuración",
                  command=self._guardar_configuracion).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Cargar Configuración",
                  command=self._cargar_configuracion).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Generar Posiciones Aleatorias",
                  command=self._generar_posiciones).pack(side=tk.LEFT, padx=5)

        ttk.Button(frame_botones, text="ACEPTAR Y SIMULAR",
                  command=self._aceptar).pack(side=tk.RIGHT, padx=5)
        ttk.Button(frame_botones, text="Cancelar",
                  command=self.root.quit).pack(side=tk.RIGHT, padx=5)

    def _crear_pestana_comercios(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Entrada
        frame_entrada = ttk.LabelFrame(frame, text="Nuevo Comercio", padding="5")
        frame_entrada.pack(fill=tk.X, pady=5)

        ttk.Label(frame_entrada, text="Nombre:").grid(row=0, column=0)
        self.entry_com_nombre = ttk.Entry(frame_entrada, width=15)
        self.entry_com_nombre.grid(row=0, column=1, padx=5)

        ttk.Label(frame_entrada, text="X:").grid(row=0, column=2)
        self.entry_com_x = ttk.Entry(frame_entrada, width=8)
        self.entry_com_x.grid(row=0, column=3, padx=5)

        ttk.Label(frame_entrada, text="Y:").grid(row=0, column=4)
        self.entry_com_y = ttk.Entry(frame_entrada, width=8)
        self.entry_com_y.grid(row=0, column=5, padx=5)

        ttk.Label(frame_entrada, text="Tiempo prep.:").grid(row=0, column=6)
        self.entry_com_tiempo = ttk.Entry(frame_entrada, width=8)
        self.entry_com_tiempo.grid(row=0, column=7, padx=5)
        self.entry_com_tiempo.insert(0, "10")

        ttk.Button(frame_entrada, text="Agregar",
                  command=self._agregar_comercio).grid(row=0, column=8, padx=10)

        # Lista
        frame_lista = ttk.LabelFrame(frame, text="Comercios", padding="5")
        frame_lista.pack(fill=tk.BOTH, expand=True, pady=5)

        headers = ['Nombre', 'X', 'Y', 'Tiempo Prep.', 'Acciones']
        for i, h in enumerate(headers):
            ttk.Label(frame_lista, text=h, font=('Arial', 10, 'bold')).grid(
                row=0, column=i, padx=5, pady=5)

        self.canvas_com = tk.Canvas(frame_lista, borderwidth=0, height=200)
        scrollbar = ttk.Scrollbar(frame_lista, orient="vertical", command=self.canvas_com.yview)
        scrollbar_x = ttk.Scrollbar(frame_lista, orient="horizontal", command=self.canvas_com.xview)
        self.frame_scroll_com = ttk.Frame(self.canvas_com)

        self.canvas_com.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=1, column=len(headers), sticky=(tk.N, tk.S))
        self.canvas_com.configure(xscrollcommand=scrollbar_x.set)
        scrollbar_x.grid(row=2, column=0, columnspan=len(headers), sticky=(tk.W, tk.E))
        self.canvas_com.grid(row=1, column=0, columnspan=len(headers), sticky=(tk.W, tk.E, tk.N, tk.S))
        self.canvas_com.create_window((4, 4), window=self.frame_scroll_com, anchor="nw")
        self.frame_scroll_com.bind("<Configure>",
            lambda e: self.canvas_com.configure(scrollregion=self.canvas_com.bbox("all")))

    def _crear_pestana_clientes(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        frame_entrada = ttk.LabelFrame(frame, text="Nuevo Cliente", padding="5")
        frame_entrada.pack(fill=tk.X, pady=5)

        ttk.Label(frame_entrada, text="Nombre:").grid(row=0, column=0)
        self.entry_cli_nombre = ttk.Entry(frame_entrada, width=15)
        self.entry_cli_nombre.grid(row=0, column=1, padx=5)

        ttk.Label(frame_entrada, text="X:").grid(row=0, column=2)
        self.entry_cli_x = ttk.Entry(frame_entrada, width=8)
        self.entry_cli_x.grid(row=0, column=3, padx=5)

        ttk.Label(frame_entrada, text="Y:").grid(row=0, column=4)
        self.entry_cli_y = ttk.Entry(frame_entrada, width=8)
        self.entry_cli_y.grid(row=0, column=5, padx=5)

        ttk.Label(frame_entrada, text="Radio máx.:").grid(row=0, column=6)
        self.entry_cli_radio = ttk.Entry(frame_entrada, width=8)
        self.entry_cli_radio.grid(row=0, column=7, padx=5)
        self.entry_cli_radio.insert(0, "15")

        ttk.Button(frame_entrada, text="Agregar",
                  command=self._agregar_cliente).grid(row=0, column=8, padx=10)

        frame_lista = ttk.LabelFrame(frame, text="Clientes", padding="5")
        frame_lista.pack(fill=tk.BOTH, expand=True, pady=5)

        headers = ['Nombre', 'X', 'Y', 'Radio Máx.', 'Acciones']
        for i, h in enumerate(headers):
            ttk.Label(frame_lista, text=h, font=('Arial', 10, 'bold')).grid(
                row=0, column=i, padx=5, pady=5)

        self.canvas_cli = tk.Canvas(frame_lista, borderwidth=0, height=200)
        scrollbar = ttk.Scrollbar(frame_lista, orient="vertical", command=self.canvas_cli.yview)
        scrollbar_x = ttk.Scrollbar(frame_lista, orient="horizontal", command=self.canvas_com.xview)
        self.frame_scroll_cli = ttk.Frame(self.canvas_cli)
        # En _crear_pestana_comercios, después de crear el canvas:
# Agregar scrollbar HORIZONTAL



        self.canvas_cli.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=1, column=len(headers), sticky=(tk.N, tk.S))
        self.canvas_com.configure(xscrollcommand=scrollbar_x.set)
        scrollbar_x.grid(row=2, column=0, columnspan=len(headers), sticky=(tk.W, tk.E))
        self.canvas_cli.grid(row=1, column=0, columnspan=len(headers), sticky=(tk.W, tk.E, tk.N, tk.S))
        self.canvas_cli.create_window((4, 4), window=self.frame_scroll_cli, anchor="nw")
        self.frame_scroll_cli.bind("<Configure>",
            lambda e: self.canvas_cli.configure(scrollregion=self.canvas_cli.bbox("all")))

    def _crear_pestana_repartidores(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        frame_entrada = ttk.LabelFrame(frame, text="Nuevo Repartidor", padding="5")
        frame_entrada.pack(fill=tk.X, pady=5)

        ttk.Label(frame_entrada, text="Nombre:").grid(row=0, column=0)
        self.entry_rep_nombre = ttk.Entry(frame_entrada, width=15)
        self.entry_rep_nombre.grid(row=0, column=1, padx=5)

        ttk.Label(frame_entrada, text="X:").grid(row=0, column=2)
        self.entry_rep_x = ttk.Entry(frame_entrada, width=8)
        self.entry_rep_x.grid(row=0, column=3, padx=5)

        ttk.Label(frame_entrada, text="Y:").grid(row=0, column=4)
        self.entry_rep_y = ttk.Entry(frame_entrada, width=8)
        self.entry_rep_y.grid(row=0, column=5, padx=5)

        ttk.Label(frame_entrada, text="Max pedidos:").grid(row=0, column=6)
        self.entry_rep_max = ttk.Entry(frame_entrada, width=5)
        self.entry_rep_max.grid(row=0, column=7, padx=5)
        self.entry_rep_max.insert(0, "2")

        ttk.Label(frame_entrada, text="Velocidad:").grid(row=0, column=8)
        self.entry_rep_vel = ttk.Entry(frame_entrada, width=5)
        self.entry_rep_vel.grid(row=0, column=9, padx=5)
        self.entry_rep_vel.insert(0, "2")

        ttk.Button(frame_entrada, text="Agregar",
                  command=self._agregar_repartidor).grid(row=0, column=10, padx=10)

        frame_lista = ttk.LabelFrame(frame, text="Repartidores", padding="5")
        frame_lista.pack(fill=tk.BOTH, expand=True, pady=5)

        headers = ['Nombre', 'X', 'Y', 'Max Ped.', 'Vel.', 'Activo', 'Acciones']
        for i, h in enumerate(headers):
            ttk.Label(frame_lista, text=h, font=('Arial', 10, 'bold')).grid(
                row=0, column=i, padx=5, pady=5)

        self.canvas_rep = tk.Canvas(frame_lista, borderwidth=0, height=200)
        scrollbar = ttk.Scrollbar(frame_lista, orient="vertical", command=self.canvas_rep.yview)
        scrollbar_x = ttk.Scrollbar(frame_lista, orient="horizontal", command=self.canvas_com.xview)
        self.frame_scroll_rep = ttk.Frame(self.canvas_rep)
        # En _crear_pestana_comercios, después de crear el canvas:
# Agregar scrollbar HORIZONTAL



        self.canvas_rep.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=1, column=len(headers), sticky=(tk.N, tk.S))
        self.canvas_com.configure(xscrollcommand=scrollbar_x.set)
        scrollbar_x.grid(row=2, column=0, columnspan=len(headers), sticky=(tk.W, tk.E))
        self.canvas_rep.grid(row=1, column=0, columnspan=len(headers), sticky=(tk.W, tk.E, tk.N, tk.S))
        self.canvas_rep.create_window((4, 4), window=self.frame_scroll_rep, anchor="nw")
        self.frame_scroll_rep.bind("<Configure>",
            lambda e: self.canvas_rep.configure(scrollregion=self.canvas_rep.bbox("all")))

    def _crear_pestana_constantes(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        frame_entrada = ttk.LabelFrame(frame, text="Nueva Constante Temporal", padding="5")
        frame_entrada.pack(fill=tk.X, pady=5)

        ttk.Label(frame_entrada, text="Nombre:").grid(row=0, column=0)
        self.entry_const_nombre = ttk.Entry(frame_entrada, width=15)
        self.entry_const_nombre.grid(row=0, column=1, padx=5)

        ttk.Label(frame_entrada, text="Valor:").grid(row=0, column=2)
        self.entry_const_valor = ttk.Entry(frame_entrada, width=8)
        self.entry_const_valor.grid(row=0, column=3, padx=5)

        ttk.Label(frame_entrada, text="Duración (s):").grid(row=0, column=4)
        self.entry_const_duracion = ttk.Entry(frame_entrada, width=8)
        self.entry_const_duracion.grid(row=0, column=5, padx=5)
        self.entry_const_duracion.insert(0, "30")

        ttk.Label(frame_entrada, text="Activo:").grid(row=0, column=6)
        self.var_const_activo = tk.BooleanVar(value=True)
        ttk.Checkbutton(frame_entrada, variable=self.var_const_activo).grid(row=0, column=7)

        ttk.Button(frame_entrada, text="Agregar",
                  command=self._agregar_constante).grid(row=0, column=8, padx=10)

        frame_lista = ttk.LabelFrame(frame, text="Constantes", padding="5")
        frame_lista.pack(fill=tk.BOTH, expand=True, pady=5)

        headers = ['Nombre', 'Valor', 'Duración', 'Activo', 'Acciones']
        for i, h in enumerate(headers):
            ttk.Label(frame_lista, text=h, font=('Arial', 10, 'bold')).grid(
                row=0, column=i, padx=5, pady=5)

        self.canvas_const = tk.Canvas(frame_lista, borderwidth=0, height=150)
        scrollbar = ttk.Scrollbar(frame_lista, orient="vertical", command=self.canvas_const.yview)
        scrollbar_x = ttk.Scrollbar(frame_lista, orient="horizontal", command=self.canvas_com.xview)
        self.frame_scroll_const = ttk.Frame(self.canvas_const)
        # En _crear_pestana_comercios, después de crear el canvas:
# Agregar scrollbar HORIZONTAL




        self.canvas_const.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=1, column=len(headers), sticky=(tk.N, tk.S))
        self.canvas_com.configure(xscrollcommand=scrollbar_x.set)
        scrollbar_x.grid(row=2, column=0, columnspan=len(headers), sticky=(tk.W, tk.E))
        self.canvas_const.grid(row=1, column=0, columnspan=len(headers), sticky=(tk.W, tk.E, tk.N, tk.S))
        self.canvas_const.create_window((4, 4), window=self.frame_scroll_const, anchor="nw")
        self.frame_scroll_const.bind("<Configure>",
            lambda e: self.canvas_const.configure(scrollregion=self.canvas_const.bbox("all")))

    def _agregar_comercio(self):
        nombre = self.entry_com_nombre.get()
        if not nombre:
            messagebox.showerror("Error", "Nombre requerido")
            return

        try:
            x = float(self.entry_com_x.get() or random.uniform(10, 90))
            y = float(self.entry_com_y.get() or random.uniform(10, 90))
            tiempo = int(self.entry_com_tiempo.get() or self.var_tiempo_preparacion_default.get())
        except ValueError:
            messagebox.showerror("Error", "Valores numéricos inválidos")
            return

        comercio = ComercioConfig(nombre, x, y, tiempo)
        self.comercios.append(comercio)
        self._crear_fila_comercio(comercio)

        self.entry_com_nombre.delete(0, tk.END)
        self.entry_com_x.delete(0, tk.END)
        self.entry_com_y.delete(0, tk.END)

    def _crear_fila_comercio(self, comercio):
        row = len(self.comercios)
        vars_fila = {}

        var_nombre = tk.StringVar(value=comercio.nombre)
        vars_fila['nombre'] = var_nombre
        ttk.Label(self.frame_scroll_com, textvariable=var_nombre, width=15).grid(
            row=row, column=0, padx=5, pady=2)

        var_x = tk.DoubleVar(value=comercio.x)
        vars_fila['x'] = var_x
        ttk.Entry(self.frame_scroll_com, textvariable=var_x, width=8).grid(
            row=row, column=1, padx=5, pady=2)

        var_y = tk.DoubleVar(value=comercio.y)
        vars_fila['y'] = var_y
        ttk.Entry(self.frame_scroll_com, textvariable=var_y, width=8).grid(
            row=row, column=2, padx=5, pady=2)

        var_tiempo = tk.IntVar(value=comercio.tiempo_preparacion)
        vars_fila['tiempo'] = var_tiempo
        ttk.Entry(self.frame_scroll_com, textvariable=var_tiempo, width=8).grid(
            row=row, column=3, padx=5, pady=2)

        ttk.Button(self.frame_scroll_com, text="Eliminar", width=8,
                  command=lambda c=comercio: self._eliminar_comercio(c)).grid(
                      row=row, column=4, padx=5, pady=2)

        self.vars_comercios[comercio] = vars_fila

    def _agregar_cliente(self):
        nombre = self.entry_cli_nombre.get()
        if not nombre:
            messagebox.showerror("Error", "Nombre requerido")
            return

        try:
            x = float(self.entry_cli_x.get() or random.uniform(10, 90))
            y = float(self.entry_cli_y.get() or random.uniform(10, 90))
            radio = int(self.entry_cli_radio.get() or self.var_radio_max_default.get())
        except ValueError:
            messagebox.showerror("Error", "Valores numéricos inválidos")
            return

        cliente = ClienteConfig(nombre, x, y, radio)
        self.clientes.append(cliente)
        self._crear_fila_cliente(cliente)

        self.entry_cli_nombre.delete(0, tk.END)
        self.entry_cli_x.delete(0, tk.END)
        self.entry_cli_y.delete(0, tk.END)

    def _crear_fila_cliente(self, cliente):
        row = len(self.clientes)
        vars_fila = {}

        var_nombre = tk.StringVar(value=cliente.nombre)
        vars_fila['nombre'] = var_nombre
        ttk.Label(self.frame_scroll_cli, textvariable=var_nombre, width=15).grid(
            row=row, column=0, padx=5, pady=2)

        var_x = tk.DoubleVar(value=cliente.x)
        vars_fila['x'] = var_x
        ttk.Entry(self.frame_scroll_cli, textvariable=var_x, width=8).grid(
            row=row, column=1, padx=5, pady=2)

        var_y = tk.DoubleVar(value=cliente.y)
        vars_fila['y'] = var_y
        ttk.Entry(self.frame_scroll_cli, textvariable=var_y, width=8).grid(
            row=row, column=2, padx=5, pady=2)

        var_radio = tk.IntVar(value=cliente.radio_max)
        vars_fila['radio'] = var_radio
        ttk.Entry(self.frame_scroll_cli, textvariable=var_radio, width=8).grid(
            row=row, column=3, padx=5, pady=2)

        ttk.Button(self.frame_scroll_cli, text="Eliminar", width=8,
                  command=lambda c=cliente: self._eliminar_cliente(c)).grid(
                      row=row, column=4, padx=5, pady=2)

        self.vars_clientes[cliente] = vars_fila

    def _agregar_repartidor(self):
        nombre = self.entry_rep_nombre.get()
        if not nombre:
            messagebox.showerror("Error", "Nombre requerido")
            return

        try:
            x = float(self.entry_rep_x.get() or random.uniform(10, 90))
            y = float(self.entry_rep_y.get() or random.uniform(10, 90))
            max_ped = int(self.entry_rep_max.get() or self.var_max_pedidos_default.get())
            vel = int(self.entry_rep_vel.get() or self.var_velocidad_default.get())
        except ValueError:
            messagebox.showerror("Error", "Valores numéricos inválidos")
            return

        repartidor = RepartidorConfig(nombre, x, y, max_ped, vel)
        self.repartidores.append(repartidor)
        self._crear_fila_repartidor(repartidor)

        self.entry_rep_nombre.delete(0, tk.END)
        self.entry_rep_x.delete(0, tk.END)
        self.entry_rep_y.delete(0, tk.END)

    def _crear_fila_repartidor(self, repartidor):
        row = len(self.repartidores)
        vars_fila = {}

        var_nombre = tk.StringVar(value=repartidor.nombre)
        vars_fila['nombre'] = var_nombre
        ttk.Label(self.frame_scroll_rep, textvariable=var_nombre, width=12).grid(
            row=row, column=0, padx=5, pady=2)

        var_x = tk.DoubleVar(value=repartidor.x)
        vars_fila['x'] = var_x
        ttk.Entry(self.frame_scroll_rep, textvariable=var_x, width=8).grid(
            row=row, column=1, padx=5, pady=2)

        var_y = tk.DoubleVar(value=repartidor.y)
        vars_fila['y'] = var_y
        ttk.Entry(self.frame_scroll_rep, textvariable=var_y, width=8).grid(
            row=row, column=2, padx=5, pady=2)

        var_max = tk.IntVar(value=repartidor.max_pedidos)
        vars_fila['max_pedidos'] = var_max
        ttk.Entry(self.frame_scroll_rep, textvariable=var_max, width=5).grid(
            row=row, column=3, padx=5, pady=2)

        var_vel = tk.IntVar(value=repartidor.velocidad)
        vars_fila['velocidad'] = var_vel
        ttk.Entry(self.frame_scroll_rep, textvariable=var_vel, width=5).grid(
            row=row, column=4, padx=5, pady=2)

        var_activo = tk.BooleanVar(value=True)
        vars_fila['activo'] = var_activo
        ttk.Checkbutton(self.frame_scroll_rep, variable=var_activo).grid(
            row=row, column=5, padx=5, pady=2)

        ttk.Button(self.frame_scroll_rep, text="Eliminar", width=8,
                  command=lambda r=repartidor: self._eliminar_repartidor(r)).grid(
                      row=row, column=6, padx=5, pady=2)

        self.vars_repartidores[repartidor] = vars_fila

    def _agregar_constante(self):
        nombre = self.entry_const_nombre.get()
        if not nombre:
            messagebox.showerror("Error", "Nombre requerido")
            return

        try:
            valor = float(self.entry_const_valor.get())
            duracion = int(self.entry_const_duracion.get())
        except ValueError:
            messagebox.showerror("Error", "Valores numéricos inválidos")
            return

        activo = self.var_const_activo.get()

        const = ConstanteTemporal(nombre, valor, duracion, activo)
        self.constantes.append(const)
        self._crear_fila_constante(const)

        self.entry_const_nombre.delete(0, tk.END)
        self.entry_const_valor.delete(0, tk.END)

    def _crear_fila_constante(self, const):
        row = len(self.constantes)
        vars_fila = {}

        var_nombre = tk.StringVar(value=const.nombre)
        vars_fila['nombre'] = var_nombre
        ttk.Entry(self.frame_scroll_const, textvariable=var_nombre, width=15).grid(
            row=row, column=0, padx=5, pady=2)

        var_valor = tk.DoubleVar(value=const.valor)
        vars_fila['valor'] = var_valor
        ttk.Entry(self.frame_scroll_const, textvariable=var_valor, width=8).grid(
            row=row, column=1, padx=5, pady=2)

        var_duracion = tk.IntVar(value=const.duracion)
        vars_fila['duracion'] = var_duracion
        ttk.Entry(self.frame_scroll_const, textvariable=var_duracion, width=8).grid(
            row=row, column=2, padx=5, pady=2)

        var_activo = tk.BooleanVar(value=const.activo)
        vars_fila['activo'] = var_activo
        ttk.Checkbutton(self.frame_scroll_const, variable=var_activo).grid(
            row=row, column=3, padx=5, pady=2)

        ttk.Button(self.frame_scroll_const, text="Eliminar", width=8,
                  command=lambda c=const: self._eliminar_constante(c)).grid(
                      row=row, column=4, padx=5, pady=2)

        self.vars_constantes[const] = vars_fila

    def _eliminar_comercio(self, comercio):
        self.comercios.remove(comercio)
        del self.vars_comercios[comercio]
        self._refrescar_lista(self.frame_scroll_com, self.comercios, self._crear_fila_comercio)

    def _eliminar_cliente(self, cliente):
        self.clientes.remove(cliente)
        del self.vars_clientes[cliente]
        self._refrescar_lista(self.frame_scroll_cli, self.clientes, self._crear_fila_cliente)

    def _eliminar_repartidor(self, repartidor):
        self.repartidores.remove(repartidor)
        del self.vars_repartidores[repartidor]
        self._refrescar_lista(self.frame_scroll_rep, self.repartidores, self._crear_fila_repartidor)

    def _eliminar_constante(self, const):
        self.constantes.remove(const)
        del self.vars_constantes[const]
        self._refrescar_lista(self.frame_scroll_const, self.constantes, self._crear_fila_constante)

    def _refrescar_lista(self, canvas_frame, lista, crear_func):
        for widget in canvas_frame.winfo_children():
            widget.destroy()
        for item in lista:
            crear_func(item)

    def _generar_posiciones(self):
        for c in self.comercios:
            c.x = random.uniform(10, 90)
            c.y = random.uniform(10, 90)
        for c in self.clientes:
            c.x = random.uniform(10, 90)
            c.y = random.uniform(10, 90)
        for r in self.repartidores:
            r.x = random.uniform(10, 90)
            r.y = random.uniform(10, 90)

        self._refrescar_lista(self.frame_scroll_com, self.comercios, self._crear_fila_comercio)
        self._refrescar_lista(self.frame_scroll_cli, self.clientes, self._crear_fila_cliente)
        self._refrescar_lista(self.frame_scroll_rep, self.repartidores, self._crear_fila_repartidor)

    def _cargar_ejemplo(self):
        self.comercios.clear()
        self.clientes.clear()
        self.repartidores.clear()
        self.constantes.clear()

        self._refrescar_lista(self.frame_scroll_com, [], None)
        self._refrescar_lista(self.frame_scroll_cli, [], None)
        self._refrescar_lista(self.frame_scroll_rep, [], None)
        self._refrescar_lista(self.frame_scroll_const, [], None)

        # Comercios ejemplo
        comercios = [
            ("McDonald's", 20, 30, 8),
            ("Burger King", 70, 25, 10),
            ("Pizza Hut", 40, 70, 12),
            ("KFC", 80, 60, 8),
        ]
        for nombre, x, y, t in comercios:
            self.comercios.append(ComercioConfig(nombre, x, y, t))

        # Clientes ejemplo
        clientes = [
            ("Carlos", 15, 40, 25),
            ("Ana", 65, 35, 20),
            ("Luis", 35, 60, 15),
            ("Marta", 85, 75, 30),
            ("Juan", 45, 20, 20),
        ]
        for nombre, x, y, r in clientes:
            self.clientes.append(ClienteConfig(nombre, x, y, r))

        # Repartidores ejemplo
        repartidores = [
            ("Repartidor1", 50, 50, 2, 2),
            ("Repartidor2", 30, 30, 3, 2),
            ("Repartidor3", 70, 70, 2, 3),
        ]
        for nombre, x, y, maxp, vel in repartidores:
            self.repartidores.append(RepartidorConfig(nombre, x, y, maxp, vel))

        # Constantes ejemplo
        constantes = [
            ("hora_pico", 0.7, 60, False),
            ("lluvia", 0.5, 120, False),
        ]
        for nombre, valor, dur, act in constantes:
            self.constantes.append(ConstanteTemporal(nombre, valor, dur, act))

        # Dibujar
        for c in self.comercios:
            self._crear_fila_comercio(c)
        for c in self.clientes:
            self._crear_fila_cliente(c)
        for r in self.repartidores:
            self._crear_fila_repartidor(r)
        for c in self.constantes:
            self._crear_fila_constante(c)

    def _actualizar_desde_interfaz(self):
        for c, v in self.vars_comercios.items():
            c.x = v['x'].get()
            c.y = v['y'].get()
            c.tiempo_preparacion = v['tiempo'].get()

        for c, v in self.vars_clientes.items():
            c.x = v['x'].get()
            c.y = v['y'].get()
            c.radio_max = v['radio'].get()

        for r, v in self.vars_repartidores.items():
            r.x = v['x'].get()
            r.y = v['y'].get()
            r.max_pedidos = v['max_pedidos'].get()
            r.velocidad = v['velocidad'].get()

    def _guardar_configuracion(self):
        self._actualizar_desde_interfaz()

        config = {
            'comercios': [{'nombre': c.nombre, 'x': c.x, 'y': c.y, 'tiempo': c.tiempo_preparacion}
                         for c in self.comercios],
            'clientes': [{'nombre': c.nombre, 'x': c.x, 'y': c.y, 'radio': c.radio_max}
                        for c in self.clientes],
            'repartidores': [{'nombre': r.nombre, 'x': r.x, 'y': r.y,
                             'max_pedidos': r.max_pedidos, 'velocidad': r.velocidad}
                            for r in self.repartidores],
            'constantes': [{'nombre': c.nombre, 'valor': c.valor,
                           'duracion': c.duracion, 'activo': c.activo}
                          for c in self.constantes],
            'global': {
                'radio_default': self.var_radio_max_default.get(),
                'max_pedidos_default': self.var_max_pedidos_default.get(),
                'tiempo_prep_default': self.var_tiempo_preparacion_default.get(),
                'velocidad_default': self.var_velocidad_default.get()
            }
        }

        with open('config_simulacion.json', 'w') as f:
            json.dump(config, f, indent=2)
        messagebox.showinfo("Éxito", "Configuración guardada")

    def _cargar_configuracion(self):
        if not os.path.exists('config_simulacion.json'):
            messagebox.showerror("Error", "No hay configuración guardada")
            return

        with open('config_simulacion.json', 'r') as f:
            config = json.load(f)

        self.comercios.clear()
        self.clientes.clear()
        self.repartidores.clear()
        self.constantes.clear()

        for c in config.get('comercios', []):
            self.comercios.append(ComercioConfig(c['nombre'], c['x'], c['y'], c['tiempo']))
        for c in config.get('clientes', []):
            self.clientes.append(ClienteConfig(c['nombre'], c['x'], c['y'], c['radio']))
        for r in config.get('repartidores', []):
            self.repartidores.append(RepartidorConfig(
                r['nombre'], r['x'], r['y'], r['max_pedidos'], r['velocidad']))
        for c in config.get('constantes', []):
            self.constantes.append(ConstanteTemporal(
                c['nombre'], c['valor'], c['duracion'], c['activo']))

        g = config.get('global', {})
        self.var_radio_max_default.set(g.get('radio_default', 15))
        self.var_max_pedidos_default.set(g.get('max_pedidos_default', 2))
        self.var_tiempo_preparacion_default.set(g.get('tiempo_prep_default', 10))
        self.var_velocidad_default.set(g.get('velocidad_default', 2))

        self._refrescar_lista(self.frame_scroll_com, self.comercios, self._crear_fila_comercio)
        self._refrescar_lista(self.frame_scroll_cli, self.clientes, self._crear_fila_cliente)
        self._refrescar_lista(self.frame_scroll_rep, self.repartidores, self._crear_fila_repartidor)
        self._refrescar_lista(self.frame_scroll_const, self.constantes, self._crear_fila_constante)

    def _aceptar(self):
        self._actualizar_desde_interfaz()
        self.root.quit()

    def ejecutar(self):
        self.root.mainloop()
        return {
            'comercios': self.comercios,
            'clientes': self.clientes,
            'repartidores': self.repartidores,
            'constantes': self.constantes,
            'radio_default': self.var_radio_max_default.get(),
            'max_pedidos_default': self.var_max_pedidos_default.get(),
            'tiempo_prep_default': self.var_tiempo_preparacion_default.get(),
            'velocidad_default': self.var_velocidad_default.get()
        }
