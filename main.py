# main.py
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import logging
import sys

from src.config_dialog import VentanaConfiguracion
from src.engine import SimulacionEngine
from src.mapa import MapaSimulacion
from src.visualization import VisualizadorTiempoReal

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("logs/simulacion.log", mode='w'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

if __name__ == "__main__":
    logger.info("=== INICIANDO SIMULADOR DE SISTEMA DE ENTREGAS ===")

    # 1. Configuración inicial
    ventana = VentanaConfiguracion()
    config = ventana.ejecutar()

    logger.info(f"Configuración cargada:")
    logger.info(f"  • Comercios: {len(config['comercios'])}")
    logger.info(f"  • Clientes: {len(config['clientes'])}")
    logger.info(f"  • Repartidores: {len(config['repartidores'])}")
    logger.info(f"  • Constantes: {len(config['constantes'])}")

    # 2. Inicializar mapa
    mapa = MapaSimulacion(size=100)
    mapa.multiplicador_global = 1.0
    mapa.ruido = 0.1

    # Después de crear el engine
    engine = SimulacionEngine(config, mapa=mapa)

    # Verificar (opcional)
    for id, r in engine.repartidores.items():
        logger.info(f"Repartidor {r.nombre} posición: ({r.x}, {r.y})")

    # 4. Sincronizar mapa con engine (UNA SOLA LLAMADA)
    mapa.cargar_desde_engine(engine)  # <-- ESTO REEMPLAZA LOS 3 BUCLES

    # 4. Configurar constantes en mapa
    mapa.configurar_desde_constantes(config['constantes'])

    # 5. Configurar visualización
    fig = plt.figure(figsize=(16, 8))

    # Subplot 1: Mapa
    ax1 = fig.add_subplot(1, 2, 1)
    mapa.ax = ax1

    # Subplot 2: Prioridades
    ax2 = fig.add_subplot(1, 2, 2)
    visual = VisualizadorTiempoReal(engine)
    visual.ax = ax2

    ax1.set_title("Mapa de Entregas", fontsize=12, fontweight='bold')
    ax2.set_title("Prioridad de Pedidos", fontsize=12, fontweight='bold')

    # 6. Función de actualización
    def actualizar(frame):
        try:
            # Avanzar simulación
            engine.avanzar_tick()

            # Actualizar gráficos
            mapa.actualizar_y_dibujar(frame)
            visual.actualizar_grafico(frame)

        except Exception as e:
            logger.error(f"Error: {e}")
            import traceback
            traceback.print_exc()

        return []

    # 7. Ejecutar
    ani = animation.FuncAnimation(fig, actualizar, interval=500, frames=200)
    plt.tight_layout()
    plt.show()

    logger.info("=== SIMULACIÓN FINALIZADA ===")
