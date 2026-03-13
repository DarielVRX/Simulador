# src/models.py
from dataclasses import dataclass, field
from typing import List, Optional
from src.config import ActorTipo
import uuid

@dataclass
class Mision:
    """Representa una tarea/misión a ser asignada."""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    nombre: str = "Misión"
    prioridad_base: float = 10.0  # Prioridad inherente al crearse
    tiempo_limite_horas: float = 24.0  # Horas desde la creación para completarla
    tick_creacion: int = 0
    tick_asignacion: Optional[int] = None
    asignado_a: Optional[str] = None

    @property
    def tiempo_restante(self, tick_actual) -> float:
        ticks_transcurridos = tick_actual - self.tick_creacion
        horas_transcurridas = ticks_transcurridos * 0.25  # 15 min ticks -> 0.25 horas
        return max(0, self.tiempo_limite_horas - horas_transcurridas)

@dataclass
class Actor:
    """Representa a los tres tipos de actores (Cliente, Operador, Sistema)."""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    nombre: str = "Actor"
    tipo: ActorTipo = ActorTipo.CLIENTE
    eficiencia: float = 1.0  # Multiplicador de prioridad
    misiones_asignadas: List[str] = field(default_factory=list)

@dataclass
class HistorialMision:
    """Para guardar el log de eventos de cada misión."""
    tick: int
    mision_id: str
    prioridad_calculada: float
    hora_simulada: str
    evento: str
