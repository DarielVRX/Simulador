# src/mapa.py
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyArrowPatch
import logging
import math
import random

logger = logging.getLogger(__name__)

class MapaSimulacion:
    def __init__(self, size=100):
        self.size = size
        self.ax = None

        # Entidades
        self.comercios = {}  # id -> objeto
        self.clientes = {}   # id -> objeto
        self.repartidores = {}  # id -> objeto

        # Parámetros de movimiento
        self.velocidad_default = 2
        self.multiplicador_global = 1
        self.ruido = 0.1

        # Constantes activas
        self.constantes = {}

    def configurar_desde_constantes(self, constantes):
        for c in constantes:
            self.constantes[c.nombre] = {
                'valor': c.valor,
                'activo': c.activo,
                'tiempo_restante': c.tiempo_restante
            }

    def agregar_comercio(self, id, nombre, x, y, tiempo_preparacion):
        self.comercios[id] = {
            'nombre': nombre,
            'x': x,
            'y': y,
            'tiempo_preparacion': tiempo_preparacion,
            'id': id
        }

    def agregar_cliente(self, id, nombre, x, y, radio_max):
        self.clientes[id] = {
            'nombre': nombre,
            'x': x,
            'y': y,
            'radio_max': radio_max,
            'id': id
        }

    def agregar_repartidor(self, id, nombre, x, y, max_pedidos, velocidad):
        self.repartidores[id] = {
            'nombre': nombre,
            'x': x,
            'y': y,
            'max_pedidos': max_pedidos,
            'velocidad': velocidad,
            'pedidos_activos': [],
            'ruta_actual': [],
            'activo': True,
            'id': id
        }

    def obtener_factor_constantes(self):
        factor = 1.0
        for nombre, const in self.constantes.items():
            if const['activo'] and any(k in nombre.lower() for k in ['velocidad', 'multi']):
                factor *= const['valor']
        return factor

    def mover_repartidores(self):
        factor = self.obtener_factor_constantes()

        for r in self.repartidores.values():
            if not r['activo']:
                continue

            if not r.get('ruta_actual'):
                logger.debug(f"{r['nombre']} no tiene ruta")
                continue

            logger.debug(f"{r['nombre']} moviéndose hacia {r['ruta_actual'][0]}")

            # Obtener siguiente destino
            destino = r['ruta_actual'][0]
            dx = destino[0] - r['x']
            dy = destino[1] - r['y']
            dist = math.sqrt(dx**2 + dy**2)

            if dist > 1:
                # Calcular velocidad
                vel_base = r['velocidad']
                vel_efectiva = vel_base * self.multiplicador_global * factor
                ruido_aleatorio = 1 + random.uniform(-self.ruido, self.ruido)
                vel_final = vel_efectiva * ruido_aleatorio

                # Mover
                paso_x = (dx / dist) * vel_final
                paso_y = (dy / dist) * vel_final

                r['x'] += paso_x
                r['y'] += paso_y

                # Mantener en mapa
                r['x'] = max(0, min(self.size, r['x']))
                r['y'] = max(0, min(self.size, r['y']))
            else:
                # Llegó al destino, quitarlo de la ruta
                logger.info(f"{r['nombre']} llegó a destino {destino}")
                r['ruta_actual'].pop(0)

    def actualizar_ruta(self, repartidor_id, nuevos_puntos):
        if repartidor_id in self.repartidores:
            self.repartidores[repartidor_id]['ruta_actual'] = nuevos_puntos

    def dibujar(self):
        if self.ax is None:
            return

        self.ax.clear()
        self.ax.set_xlim(0, self.size)
        self.ax.set_ylim(0, self.size)
        self.ax.set_aspect('equal')
        self.ax.grid(True, alpha=0.3, linestyle='--')

        # Dibujar comercios (cuadrados rojos)
        for c in self.comercios.values():
            rect = Rectangle((c['x']-3, c['y']-3), 6, 6,
                           color='red', alpha=0.7, zorder=3)
            self.ax.add_patch(rect)
            self.ax.text(c['x'], c['y']-8, c['nombre'],
                        ha='center', fontsize=8, fontweight='bold')
            self.ax.text(c['x'], c['y']+8, f"Prep:{c['tiempo_preparacion']}s",
                        ha='center', fontsize=7)

        # Dibujar clientes (círculos azules)
        for cl in self.clientes.values():
            circle = Circle((cl['x'], cl['y']), radius=3,
                          color='blue', alpha=0.7, zorder=3)
            self.ax.add_patch(circle)
            self.ax.text(cl['x'], cl['y']-8, cl['nombre'],
                        ha='center', fontsize=8, fontweight='bold')

            # Dibujar radio de alcance
            radio_circle = Circle((cl['x'], cl['y']), radius=cl['radio_max'],
                                 color='blue', alpha=0.1, fill=True, zorder=1)
            self.ax.add_patch(radio_circle)

        # Dibujar repartidores (triángulos verdes)
        for r in self.repartidores.values():
            if not r['activo']:
                continue

            # Triángulo apuntando en dirección del movimiento
            angle = 0
            if r['ruta_actual']:
                dx = r['ruta_actual'][0][0] - r['x']
                dy = r['ruta_actual'][0][1] - r['y']
                if abs(dx) > 0.1 or abs(dy) > 0.1:
                    angle = math.degrees(math.atan2(dy, dx))

            triangle = self._crear_triangulo(r['x'], r['y'], angle, 5)
            self.ax.add_patch(triangle)

            # Información del repartidor
            num_pedidos = r.get('pedidos_activos', 0)
            if not isinstance(num_pedidos, (list, tuple, dict)):
                num_pedidos = 0
            info = f"{r['nombre']}\nP:{num_pedidos}/{r['max_pedidos']}"
            self.ax.text(r['x'], r['y']+12, info,
                        ha='center', fontsize=7,
                        bbox=dict(boxstyle='round', facecolor='white', alpha=0.7))

            # Dibujar ruta
            if r['ruta_actual']:
                puntos = [(r['x'], r['y'])] + r['ruta_actual']
                for i in range(len(puntos)-1):
                    arrow = FancyArrowPatch(puntos[i], puntos[i+1],
                                          arrowstyle='->', color='green',
                                          alpha=0.5, linewidth=1.5)
                    self.ax.add_patch(arrow)

        # Leyenda
        self.ax.plot([], [], 'rs', label='Comercios')
        self.ax.plot([], [], 'bo', label='Clientes')
        self.ax.plot([], [], 'g^', label='Repartidores')
        self.ax.legend(loc='upper right', fontsize=8)

        # Título con info
        info_text = f"Multi Global: x{self.multiplicador_global} | Ruido: ±{self.ruido*100}%"
        self.ax.set_title(info_text, fontsize=10)

    def _crear_triangulo(self, x, y, angle, size):
        import matplotlib.patches as patches
        import math

        # Puntos del triángulo (apuntando a la derecha inicialmente)
        points = [(x + size, y),
                 (x - size/2, y - size/2),
                 (x - size/2, y + size/2)]

        # Rotar
        if angle != 0:
            rad = math.radians(angle)
            cos_a = math.cos(rad)
            sin_a = math.sin(rad)
            rotated = []
            for px, py in points:
                dx = px - x
                dy = py - y
                rx = x + dx * cos_a - dy * sin_a
                ry = y + dx * sin_a + dy * cos_a
                rotated.append((rx, ry))
            points = rotated

        return patches.Polygon(points, closed=True, color='green', alpha=0.8)

    def actualizar_y_dibujar(self, frame):
        self.mover_repartidores()
        self.dibujar()

    def cargar_desde_engine(self, engine):
        """Carga todas las entidades desde el engine"""
        for id, c in engine.comercios.items():
            self.agregar_comercio(id, c.nombre, c.x, c.y, c.tiempo_preparacion_actual)
        for id, c in engine.clientes.items():
            self.agregar_cliente(id, c.nombre, c.x, c.y, c.radio_max)
        for id, r in engine.repartidores.items():
            self.agregar_repartidor(id, r.nombre, r.x, r.y, r.max_pedidos, r.velocidad_base)

            # En mapa.py, añade este método:
    def sincronizar_con_engine(self, engine):
        self.comercios = engine.comercios
        self.clientes = engine.clientes
        self.repartidores = engine.repartidores

    def obtener_repartidor(self, id):
        return self.repartidores.get(id)
