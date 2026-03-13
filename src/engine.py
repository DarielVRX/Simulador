# src/engine.py
import logging
import random
import uuid

from src.models import Comercio, Cliente, Repartidor, Pedido
from src.assignment_engine import AsignadorPedidos

logger = logging.getLogger(__name__)

class SimulacionEngine:
    def __init__(self, config, mapa=None):
        self.tick_actual = 0
        self.config = config  # Guardar configuración
        self.mapa = mapa

        # INICIALIZAR DICCIONARIOS
        self.comercios = {}
        self.clientes = {}
        self.repartidores = {}
        self.pedidos = {}
        self.pedidos_pendientes = []

        # Cargar entidades directamente desde config
        self._cargar_desde_config()

        self.asignador = AsignadorPedidos(
            self.repartidores,
            self.comercios,
            self.clientes
        )

        logger.info(f"Motor iniciado con {len(self.comercios)} comercios, "
                f"{len(self.clientes)} clientes, {len(self.repartidores)} repartidores")

    def _cargar_desde_config(self):
        """Carga entidades directamente desde la configuración"""
        config = self.config

        # Comercios
        for i, c in enumerate(config['comercios']):
            id = f"COM_{i}"
            # Acceso directo a atributos (c es un objeto ComercioConfig)
            self.comercios[id] = Comercio(
                id,
                c.nombre,
                c.x,          # <-- así, sin getattr
                c.y,
                c.tiempo_preparacion
            )
            logger.info(f"Comercio cargado: {c.nombre} en ({c.x}, {c.y})")

        # Clientes
        for i, c in enumerate(config['clientes']):
            id = f"CLI_{i}"
            self.clientes[id] = Cliente(
                id,
                c.nombre,
                c.x,
                c.y,
                c.radio_max
            )
            logger.info(f"Cliente cargado: {c.nombre} en ({c.x}, {c.y})")

        # Repartidores
        for i, r in enumerate(config['repartidores']):
            id = f"REP_{i}"
            self.repartidores[id] = Repartidor(
                id,
                r.nombre,
                r.x,
                r.y,
                r.max_pedidos
            )
            self.repartidores[id].velocidad_base = r.velocidad
            logger.info(f"Repartidor cargado: {r.nombre} en ({r.x}, {r.y})")

    def _inicializar_entidades_desde_config(self):  # <-- NUEVO MÉTODO
        """Inicializa entidades usando la configuración del dialog"""
        # Comercios
        for i, c in enumerate(self.config['comercios']):
            id = f"COM_{i}"
            self.comercios[id] = Comercio(
                id, c.nombre, c.x, c.y, c.tiempo_preparacion
            )

        # Clientes
        for i, c in enumerate(self.config['clientes']):
            id = f"CLI_{i}"
            self.clientes[id] = Cliente(
                id, c.nombre, c.x, c.y, c.radio_max
            )

        # Repartidores
        for i, r in enumerate(self.config['repartidores']):
            id = f"REP_{i}"
            self.repartidores[id] = Repartidor(
                id, r.nombre, r.x, r.y, r.max_pedidos
            )
            self.repartidores[id].velocidad_base = r.velocidad

    def avanzar_tick(self):
        self.tick_actual += 1
        logger.info(f"--- Tick {self.tick_actual} ---")

        # 1. Generar nuevos pedidos aleatorios
        self._generar_pedidos()

        # 2. Intentar asignar pedidos pendientes
        self._asignar_pedidos()

        # 3. Actualizar estado de repartidores
        self._actualizar_repartidores()

        # 4. Limpiar pedidos completados
        self._limpiar_completados()

    def _generar_pedidos(self):
        # Generar en tick 1 y luego cada X ticks
        if (self.tick_actual == 1 or self.tick_actual % 100 == 0) and self.clientes and self.comercios:
            num_pedidos = random.randint(1, 5)
            for _ in range(num_pedidos):
                cliente_id = random.choice(list(self.clientes.keys()))
                comercio_id = random.choice(list(self.comercios.keys()))

                pedido = Pedido(
                    f"PED_{len(self.pedidos)}",
                    cliente_id,
                    comercio_id,
                    self.tick_actual
                )
                self.pedidos[pedido.id] = pedido
                self.pedidos_pendientes.append(pedido.id)

                logger.info(f"Nuevo pedido: {pedido.id} - "
                           f"Cliente: {self.clientes[cliente_id].nombre} - "
                           f"Comercio: {self.comercios[comercio_id].nombre}")

    def _asignar_pedidos(self):
        for pedido_id in self.pedidos_pendientes[:]:
            pedido = self.pedidos[pedido_id]

            # Intentar asignar
            exito, resultado = self.asignador.asignar_pedido(pedido)

            if exito:
                self.pedidos_pendientes.remove(pedido_id)
                logger.info(f"Pedido {pedido_id} asignado a {resultado.nombre}")
                self._actualizar_ruta_mapa(resultado)
            else:
                logger.debug(f"Pedido {pedido_id} no asignado: {resultado}")

    def _actualizar_ruta_mapa(self, repartidor):
        """Convierte los pedidos activos en puntos de ruta para el mapa"""
        if not self.mapa:
            return

        puntos = []
        for pa in repartidor.pedidos_activos:
            # Agregar punto del comercio si aún no se ha visitado o está pendiente
            if pa.estado in ["camino_comercio", "esperando_preparacion"]:
                puntos.append((pa.comercio.x, pa.comercio.y))
            # Siempre agregar el punto del cliente (aún no entregado)
            if pa.estado != "completado":
                puntos.append((pa.cliente.x, pa.cliente.y))

        logger.info(f"Ruta para {repartidor.nombre}: {len(puntos)} puntos")
        self.mapa.actualizar_ruta(repartidor.id, puntos)

    def _actualizar_repartidores(self):
        for r in self.repartidores.values():
            if not r.pedidos_activos:
                continue

            # Actualizar estado de cada pedido activo
            for pa in r.pedidos_activos:
                if pa.estado == "camino_comercio":
                    # Verificar si llegó al comercio
                    dist = self._distancia(r.x, r.y, pa.comercio.x, pa.comercio.y)
                    if dist < 3:  # Llegó
                        pa.estado = "esperando_preparacion"
                        pa.tick_llegada_comercio = self.tick_actual
                        logger.info(f"{r.nombre} llegó a comercio {pa.comercio.nombre}")

                elif pa.estado == "esperando_preparacion":
                    # Esperar tiempo de preparación
                    ticks_espera = pa.tiempo_preparacion // 2  # 1 tick = 0.5s? Ajustar
                    if self.tick_actual - pa.tick_llegada_comercio >= ticks_espera:
                        pa.estado = "camino_cliente"
                        pa.tick_salida_comercio = self.tick_actual
                        logger.info(f"{r.nombre} salió de {pa.comercio.nombre} hacia cliente")

                elif pa.estado == "camino_cliente":
                    # Verificar si llegó al cliente
                    dist = self._distancia(r.x, r.y, pa.cliente.x, pa.cliente.y)
                    if dist < 3:
                        pa.estado = "completado"
                        pa.tick_llegada_cliente = self.tick_actual
                        logger.info(f"{r.nombre} entregó pedido a {pa.cliente.nombre}")

            # Recalcular ruta
            self.asignador.recalcular_ruta(r)

    def _limpiar_completados(self):
        for r in self.repartidores.values():
            # Contar antes
            antes = len(r.pedidos_activos)

            # Filtrar solo los no completados
            r.pedidos_activos = [p for p in r.pedidos_activos if p.estado != "completado"]

            # Si se liberó espacio, loguearlo
            despues = len(r.pedidos_activos)
            if despues < antes:
                logger.info(f"{r.nombre} liberó {antes - despues} pedido(s). Ahora tiene {despues}/{r.max_pedidos}")

                # Recalcular ruta y actualizar mapa
                self.asignador.recalcular_ruta(r)
                self._actualizar_ruta_mapa(r)

    def _distancia(self, x1, y1, x2, y2):
        return ((x2-x1)**2 + (y2-y1)**2)**0.5

    def obtener_datos_mapa(self):
        """Devuelve datos para actualizar el mapa"""
        return {
            'comercios': {id: {'x': c.x, 'y': c.y, 'nombre': c.nombre}
                         for id, c in self.comercios.items()},
            'clientes': {id: {'x': c.x, 'y': c.y, 'nombre': c.nombre, 'radio': c.radio_max}
                        for id, c in self.clientes.items()},
            'repartidores': {id: {
                'x': r.x, 'y': r.y, 'nombre': r.nombre,
                'pedidos': len(r.pedidos_activos),
                'max': r.max_pedidos,
                'activo': r.activo,
                'ruta': [(p.comercio.x, p.comercio.y) if p.estado == 'camino_comercio'
                        else (p.cliente.x, p.cliente.y) for p in r.pedidos_activos]
            } for id, r in self.repartidores.items()}
        }
