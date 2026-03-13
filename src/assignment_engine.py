# src/assignment_engine.py
import logging
import math
from src.models import PedidoAsignado  # <-- AGREGAR ESTA LÍNEA

logger = logging.getLogger(__name__)

class AsignadorPedidos:
    # ... resto del código igual ...
    def __init__(self, repartidores, comercios, clientes):
        self.repartidores = repartidores
        self.comercios = comercios
        self.clientes = clientes

    def distancia(self, x1, y1, x2, y2):
        return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)

    def es_viable_cliente_comercio(self, cliente, comercio):
        dist = self.distancia(cliente.x, cliente.y, comercio.x, comercio.y)
        return dist <= cliente.radio_max

    def repartidor_disponible(self, repartidor):
        return repartidor.activo and len(repartidor.pedidos_activos) < repartidor.max_pedidos

    def calcular_distancia_ruta(self, repartidor, comercio_nuevo, cliente_nuevo):
        if not repartidor.pedidos_activos:
            return True, 0

        # Punto actual del repartidor
        px, py = repartidor.x, repartidor.y

        # Determinar destino actual (primer punto no completado)
        destino_actual = None
        for pa in repartidor.pedidos_activos:
            if pa.estado == "camino_comercio":
                destino_actual = (pa.comercio.x, pa.comercio.y)
                break
            elif pa.estado == "camino_cliente":
                destino_actual = (pa.cliente.x, pa.cliente.y)
                break

        if not destino_actual:
            return True, 0

        # Verificar si el nuevo comercio acerca al repartidor a su destino
        dist_actual_a_destino = self.distancia(px, py, destino_actual[0], destino_actual[1])
        dist_comercio_a_destino = self.distancia(comercio_nuevo.x, comercio_nuevo.y,
                                                destino_actual[0], destino_actual[1])

        # Regla 1: El nuevo comercio debe acercar al destino
        if dist_comercio_a_destino > dist_actual_a_destino * 1.2:  # Tolerancia 20%
            return False, "El nuevo comercio no acerca al destino actual"

        # Regla 2: Verificar distancia entre clientes/comercios según el caso
        ultimo_pedido = repartidor.pedidos_activos[-1]

        if ultimo_pedido.estado == "camino_comercio":
            # Comparar cliente nuevo con comercio del último pedido
            dist_ref = self.distancia(cliente_nuevo.x, cliente_nuevo.y,
                                     ultimo_pedido.comercio.x, ultimo_pedido.comercio.y)
            if dist_ref > 30:  # Umbral configurable
                return False, "Cliente demasiado lejos del comercio anterior"
        else:
            # Comparar con cliente del último pedido
            dist_ref = self.distancia(cliente_nuevo.x, cliente_nuevo.y,
                                     ultimo_pedido.cliente.x, ultimo_pedido.cliente.y)
            if dist_ref > 30:
                return False, "Clientes demasiado separados"

        return True, 0

    def encontrar_mejor_repartidor(self, pedido, cliente, comercio):
        candidatos = []

        for r in self.repartidores.values():
            if not self.repartidor_disponible(r):
                continue

            viable, motivo = self.calcular_distancia_ruta(r, comercio, cliente)
            if viable:
                dist = self.distancia(r.x, r.y, comercio.x, comercio.y)
                candidatos.append((r, dist))
                logger.debug(f"Repartidor {r.nombre} viable a {dist:.1f} unidades")
            else:
                logger.debug(f"Repartidor {r.nombre} no viable: {motivo}")

        if not candidatos:
            return None, "No hay repartidores viables"

        candidatos.sort(key=lambda x: x[1])
        return candidatos[0][0], None

    def asignar_pedido(self, pedido):
        cliente = self.clientes[pedido.cliente_id]
        comercio = self.comercios[pedido.comercio_id]

        # Verificar distancia cliente-comercio
        if not self.es_viable_cliente_comercio(cliente, comercio):
            return False, f"Cliente demasiado lejos del comercio ({cliente.radio_max} unidades máx)"

        # Encontrar mejor repartidor
        repartidor, error = self.encontrar_mejor_repartidor(pedido, cliente, comercio)

        if not repartidor:
            return False, error

        # Crear pedido asignado
        pedido_asignado = PedidoAsignado(
            pedido, comercio, cliente,
            comercio.tiempo_preparacion_actual
        )

        repartidor.pedidos_activos.append(pedido_asignado)
        logger.info(f"Repartidor {repartidor.nombre} ahora tiene {len(repartidor.pedidos_activos)} pedidos activos")
        pedido.repartidor_id = repartidor.id
        pedido.estado = "asignado"

        logger.info(f"Pedido {pedido.id} asignado a {repartidor.nombre}")

        return True, repartidor

    def recalcular_ruta(self, repartidor):
        if not repartidor.pedidos_activos:
            repartidor.ruta_actual = []
            return

        # Construir lista de puntos a visitar
        puntos = []
        for pa in repartidor.pedidos_activos:
            if pa.estado in ["camino_comercio", "esperando_preparacion"]:
                puntos.append(('comercio', pa.comercio, pa))
            puntos.append(('cliente', pa.cliente, pa))

        # Ordenar por cercanía desde posición actual
        px, py = repartidor.x, repartidor.y
        puntos_con_distancia = []

        for punto in puntos:
            dist = self.distancia(px, py, punto[1].x, punto[1].y)
            puntos_con_distancia.append((dist, punto))

        puntos_con_distancia.sort(key=lambda x: x[0])
        repartidor.ruta_actual = [p[1] for p in puntos_con_distancia]
