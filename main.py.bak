# src/visualization.py
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from collections import defaultdict
from src.engine import SimulacionEngine
import logging

logger = logging.getLogger(__name__)

class VisualizadorTiempoReal:
    def __init__(self, engine: SimulacionEngine):
        self.engine = engine
        self.fig, self.ax = plt.subplots(figsize=(10, 5))
        self.lineas = {}  # Para guardar las líneas de cada misión
        self.datos_prioridad = defaultdict(list)  # mision_id -> lista de prioridades
        self.datos_tick = []

        # Configurar el gráfico
        self.ax.set_xlabel('Tick de Simulación')
        self.ax.set_ylabel('Prioridad Calculada')
        self.ax.set_title('Evolución de Prioridades en Tiempo Real')
        self.ax.grid(True)

    def actualizar_grafico(self, frame):
        """Esta función es llamada por matplotlib.animation para cada frame."""
        try:
            # Avanzar la simulación un tick
            self.engine.avanzar_tick()

            # Recoger los últimos datos del historial para este tick
            tick_actual = self.engine.tick_actual
            self.datos_tick.append(tick_actual)

            # Actualizar datos para cada misión activa (pendiente o recién asignada)
            misiones_activas = set(self.engine.misiones_pendientes)
            # Incluir misiones asignadas en este tick para ver su prioridad final
            for m in self.engine.misiones.values():
                if m.tick_asignacion == tick_actual:
                    misiones_activas.add(m.id)

            for mision_id in misiones_activas:
                # Buscar el último registro de prioridad para esta misión en el historial
                prioridad_reciente = None
                for record in reversed(self.engine.historial):
                    if record.mision_id == mision_id and record.evento == "Prioridad calculada":
                        prioridad_reciente = record.prioridad_calculada
                        break

                if prioridad_reciente is not None:
                    self.datos_prioridad[mision_id].append(prioridad_reciente)

                    # Actualizar o crear la línea en el gráfico
                    if mision_id in self.lineas:
                        self.lineas[mision_id].set_data(self.datos_tick[-len(self.datos_prioridad[mision_id]):],
                                                        self.datos_prioridad[mision_id])
                    else:
                        linea, = self.ax.plot(self.datos_tick[-len(self.datos_prioridad[mision_id]):],
                                              self.datos_prioridad[mision_id],
                                              label=f"{self.engine.misiones[mision_id].nombre[:10]}")
                        self.lineas[mision_id] = linea

            # Ajustar límites del eje
            if self.datos_tick:
                self.ax.set_xlim(0, max(self.datos_tick) + 5)
                todos_valores = [v for sublist in self.datos_prioridad.values() for v in sublist]
                if todos_valores:
                    max_val = max(todos_valores) * 1.1
                    self.ax.set_ylim(0, max_val if max_val > 0 else 10)

            # Mostrar leyenda (puede crecer mucho, en una versión real se limitaría)
            if len(self.lineas) > 0 and not self.ax.get_legend():
                self.ax.legend(loc='upper left', fontsize='x-small')

        except Exception as e:
            logger.error(f"Error en actualización gráfica: {e}")
            raise

        return list(self.lineas.values())

    def ejecutar(self, intervalo_ms=1000, ticks_totales=100):
        """
        Ejecuta la simulación con visualización.
        :param intervalo_ms: Milisegundos entre cada tick de simulación (velocidad).
        :param ticks_totales: Número de ticks a simular.
        """
        ani = animation.FuncAnimation(self.fig, self.actualizar_grafico,
                                      frames=ticks_totales, interval=intervalo_ms, blit=False, repeat=False)
        plt.show()
