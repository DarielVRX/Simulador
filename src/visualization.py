# src/visualization.py
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)

class VisualizadorTiempoReal:
    def __init__(self, engine):
        self.engine = engine
        self.fig = None
        self.ax = None
        self.lineas = {}
        self.datos_prioridad = defaultdict(list)
        self.datos_tick = []

    def _calcular_prioridad_pedido(self, pedido):
        """Calcula prioridad basada en tiempo de espera"""
        ticks_espera = self.engine.tick_actual - pedido.tick_creacion
        return ticks_espera * 10  # Prioridad = tiempo * 10

    def actualizar_grafico(self, frame):
        if self.ax is None:
            return []

        try:
            tick_actual = self.engine.tick_actual
            self.datos_tick.append(tick_actual)

            # Mantener últimos 50 puntos
            if len(self.datos_tick) > 50:
                self.datos_tick.pop(0)

            # Actualizar prioridades de pedidos pendientes
            for pedido_id in self.engine.pedidos_pendientes:
                pedido = self.engine.pedidos[pedido_id]
                prioridad = self._calcular_prioridad_pedido(pedido)

                self.datos_prioridad[pedido_id].append(prioridad)
                if len(self.datos_prioridad[pedido_id]) > 50:
                    self.datos_prioridad[pedido_id].pop(0)

                # Crear o actualizar línea
                if pedido_id in self.lineas:
                    x_data = self.datos_tick[-len(self.datos_prioridad[pedido_id]):]
                    y_data = self.datos_prioridad[pedido_id]
                    if len(x_data) == len(y_data):
                        self.lineas[pedido_id].set_data(x_data, y_data)
                else:
                    x_data = self.datos_tick[-len(self.datos_prioridad[pedido_id]):]
                    y_data = self.datos_prioridad[pedido_id]
                    if len(x_data) == len(y_data):
                        cliente = self.engine.clientes[pedido.cliente_id].nombre[:8]
                        linea, = self.ax.plot(x_data, y_data,
                                             label=f"{pedido_id}-{cliente}",
                                             linewidth=2)
                        self.lineas[pedido_id] = linea

            # Limpiar líneas de pedidos asignados
            for pedido_id in list(self.lineas.keys()):
                if pedido_id not in self.engine.pedidos:
                    self.lineas[pedido_id].remove()
                    del self.lineas[pedido_id]
                    if pedido_id in self.datos_prioridad:
                        del self.datos_prioridad[pedido_id]

            # Ajustar ejes
            if self.datos_tick:
                self.ax.set_xlim(max(0, min(self.datos_tick)), max(self.datos_tick) + 2)
                if self.datos_prioridad:
                    todos = [v for sub in self.datos_prioridad.values() for v in sub]
                    if todos:
                        self.ax.set_ylim(0, max(todos) * 1.1)

            # Leyenda
            if len(self.lineas) > 0 and frame % 10 == 0:
                if self.ax.get_legend():
                    self.ax.get_legend().remove()
                # Mostrar últimas 8 líneas
                items = list(self.lineas.items())[-8:]
                if items:
                    self.ax.legend([l for _, l in items],
                                  [f"P{i}" for i, _ in items],
                                  loc='upper left', fontsize='x-small')

        except Exception as e:
            logger.error(f"Error en gráfico: {e}")

        return list(self.lineas.values())
