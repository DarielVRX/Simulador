# src/engine.py
import logging
from typing import List, Dict, Optional
from src import config
from src.models import Actor, Mision, HistorialMision
from src.priority_engine import calcular_prioridad, calcular_prioridad_ajustada_actor

logger = logging.getLogger(__name__)

class SimulacionEngine:
    def __init__(self):
        self.tick_actual = 0
        self.hora_simulada = 0  # Empieza a las 00:00
        self.actores: Dict[str, Actor] = {}
        self.misiones: Dict[str, Mision] = {}
        self.historial: List[HistorialMision] = []
        self.misiones_pendientes: List[str] = []  # IDs de misiones no asignadas
        self._inicializar_actores()

    def _inicializar_actores(self):
        """Carga los actores desde la config."""
        for data in config.ACTORES_INICIALES:
            actor = Actor(nombre=data["nombre"], tipo=data["tipo"], eficiencia=data["eficiencia"])
            self.actores[actor.id] = actor
        logger.info(f"Actores inicializados: {[a.nombre for a in self.actores.values()]}")

    def avanzar_tick(self):
        """Avanza un tick de simulación."""
        self.tick_actual += 1
        self.hora_simulada = (self.hora_simulada + config.TICK_DURATION_MINUTES / 60) % 24
        logger.info(f"--- Tick {self.tick_actual} | Hora Simulada: {self._hora_formateada()} ---")

        # 1. Generar nuevas misiones (aleatorio simple para pruebas)
        self._generar_misiones()

        # 2. Calcular prioridades de todas las misiones pendientes
        prioridades = self._calcular_prioridades_pendientes()

        # 3. Asignar la misión de mayor prioridad a un actor (si hay)
        self._asignar_mejor_mision(prioridades)

        # 4. Actualizar estado de misiones (ej: verificar si expiraron)
        self._limpiar_misiones_expiradas()

    def _hora_formateada(self) -> str:
        """Devuelve la hora simulada en formato HH:MM."""
        horas = int(self.hora_simulada)
        minutos = int((self.hora_simulada - horas) * 60)
        return f"{horas:02d}:{minutos:02d}"

    def _generar_misiones(self):
        """Genera una nueva misión de prueba cada ciertos ticks."""
        # Ejemplo: generar una misión cada 4 ticks (cada hora)
        if self.tick_actual % 4 == 0:
            nueva_mision = Mision(
                nombre=f"Mision_{self.tick_actual}",
                prioridad_base=10.0,  # Prioridad base configurable
                tiempo_limite_horas=8.0,  # 8 horas para completarse
                tick_creacion=self.tick_actual
            )
            self.misiones[nueva_mision.id] = nueva_mision
            self.misiones_pendientes.append(nueva_mision.id)
            logger.info(f"Nueva misión generada: {nueva_mision.nombre} (ID: {nueva_mision.id})")

    def _calcular_prioridades_pendientes(self) -> Dict[str, float]:
        """Calcula la prioridad actual para cada misión pendiente."""
        prioridades = {}
        for mision_id in self.misiones_pendientes:
            mision = self.misiones[mision_id]
            prioridad = calcular_prioridad(mision, self.tick_actual, int(self.hora_simulada))
            prioridades[mision_id] = prioridad

            # Guardar en historial
            self.historial.append(HistorialMision(
                tick=self.tick_actual,
                mision_id=mision_id,
                prioridad_calculada=prioridad,
                hora_simulada=self._hora_formateada(),
                evento="Prioridad calculada"
            ))
        return prioridades

    def _asignar_mejor_mision(self, prioridades: Dict[str, float]):
        """Encuentra la misión con mayor prioridad y la asigna al mejor actor."""
        if not prioridades:
            logger.debug("No hay misiones pendientes para asignar.")
            return

        # Encontrar la misión con la prioridad más alta (sin ajuste de actor aún)
        mision_id_mejor = max(prioridades, key=prioridades.get)
        mision = self.misiones[mision_id_mejor]
        prioridad_base_mejor = prioridades[mision_id_mejor]

        # Encontrar el actor más eficiente disponible (aquí simplificamos: todos disponibles)
        # En un caso real, aquí filtrarías por capacidad, ubicación, etc.
        if not self.actores:
            logger.warning("No hay actores para asignar misiones.")
            return

        # Elegir el actor que maximice la prioridad ajustada (el más eficiente)
        mejor_actor = max(self.actores.values(), key=lambda a: a.eficiencia)
        prioridad_ajustada = calcular_prioridad_ajustada_actor(prioridad_base_mejor, mejor_actor)

        # Asignar
        mision.asignado_a = mejor_actor.id
        mision.tick_asignacion = self.tick_actual
        mejor_actor.misiones_asignadas.append(mision.id)
        self.misiones_pendientes.remove(mision.id)

        logger.info(f"ASIGNACIÓN: Misión '{mision.nombre}' (Prioridad: {prioridad_base_mejor:.2f}) "
                    f"asignada a '{mejor_actor.nombre}'. Prioridad ajustada: {prioridad_ajustada:.2f}")

        self.historial.append(HistorialMision(
            tick=self.tick_actual,
            mision_id=mision.id,
            prioridad_calculada=prioridad_base_mejor,
            hora_simulada=self._hora_formateada(),
            evento=f"Asignada a {mejor_actor.nombre}"
        ))

    def _limpiar_misiones_expiradas(self):
        """Elimina misiones que superaron su tiempo límite sin asignar."""
        expiradas = []
        for mision_id in self.misiones_pendientes[:]:  # Iterar sobre copia
            mision = self.misiones[mision_id]
            if mision.tiempo_restante(self.tick_actual) <= 0:
                logger.warning(f"Misión '{mision.nombre}' expiró sin ser asignada.")
                self.misiones_pendientes.remove(mision_id)
                expiradas.append(mision_id)
                self.historial.append(HistorialMision(
                    tick=self.tick_actual,
                    mision_id=mision.id,
                    prioridad_calculada=0,
                    hora_simulada=self._hora_formateada(),
                    evento="EXPIRÓ"
                ))
        # Opcional: Podrías moverlas a otro estado, pero aquí las dejamos en el diccionario general.
