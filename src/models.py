# src/models.py
import random

class Comercio:
    def __init__(self, id, nombre, x, y, tiempo_preparacion_base=10):
        self.id = id
        self.nombre = nombre
        self.x = x
        self.y = y
        self.tiempo_preparacion_base = tiempo_preparacion_base
        self.tiempo_preparacion_actual = tiempo_preparacion_base

class Cliente:
    def __init__(self, id, nombre, x, y, radio_max=15):
        self.id = id
        self.nombre = nombre
        self.x = x
        self.y = y
        self.radio_max = radio_max

class Repartidor:
    def __init__(self, id, nombre, x, y, max_pedidos=2):
        self.id = id
        self.nombre = nombre
        self.x = x
        self.y = y
        self.max_pedidos = max_pedidos
        self.pedidos_activos = []
        self.activo = True
        self.ruta_actual = []
        self.velocidad_base = 2

class Pedido:
    def __init__(self, id, cliente_id, comercio_id, tick_creacion):
        self.id = id
        self.cliente_id = cliente_id
        self.comercio_id = comercio_id
        self.tick_creacion = tick_creacion
        self.estado = "pendiente"
        self.repartidor_id = None

class PedidoAsignado:
    def __init__(self, pedido, comercio, cliente, tiempo_preparacion):
        self.pedido = pedido
        self.comercio = comercio
        self.cliente = cliente
        self.tiempo_preparacion = tiempo_preparacion
        self.estado = "camino_comercio"
        self.tick_llegada_comercio = None
        self.tick_salida_comercio = None
        self.tick_llegada_cliente = None
