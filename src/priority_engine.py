# src/priority_engine.py
import logging
from src import config
from src.models import Mision

logger = logging.getLogger(__name__)

def calcular_prioridad(mision: Mision, tick_actual: int, hora_del_dia: int) -> float:
    """
    Calcula la prioridad dinámica de una misión.
    Integra los conceptos de:
    - PDF1: Penalización por hora pico (hora del día)
    - PDF2: Incentivo por hora valle (incluido en 'calcular_penalizacion_tiempo')
    - PDF3: Decadencia si no se asigna (a través del tiempo restante)
    """
    # 1. Factor de penalización horaria (Hora pico/valle) - PDF1 y PDF2
    factor_horario = config.calcular_penalizacion_tiempo(hora_del_dia)

    # 2. Factor de urgencia (Incentivo por tiempo restante) - PDF3
    #    Si el tiempo se acaba, la prioridad se dispara.
    tiempo_restante = mision.tiempo_restante(tick_actual)
    factor_urgencia = config.calcular_incentivo_urgencia(tiempo_restante)

    # 3. La prioridad final es la base, modificada por los factores.
    #    La eficiencia del actor se aplicará en la asignación, no aquí.
    prioridad_dinamica = mision.prioridad_base * factor_horario * factor_urgencia

    # Loggear el cálculo para depuración
    logger.debug(f"Calc Prioridad [Misión:{mision.nombre} | Hora:{hora_del_dia:02d}:00 | "
                 f"T.rest:{tiempo_restante:.1f}h | FactorH:{factor_horario:.2f} | "
                 f"FactorU:{factor_urgencia:.2f}] = {prioridad_dinamica:.2f}")

    return prioridad_dinamica

def calcular_prioridad_ajustada_actor(prioridad_mision: float, actor) -> float:
    """Ajusta la prioridad de la misión según la eficiencia del actor."""
    return prioridad_mision * actor.eficiencia

