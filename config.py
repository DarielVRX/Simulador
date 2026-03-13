# src/config.py
import math
from enum import Enum

# --- Tiempo de Simulación ---
TICK_DURATION_MINUTES = 15  # Cada tick representa 15 minutos
HORAS_PICO = [7, 8, 9, 17, 18, 19]  # Horas del día (0-23) consideradas pico

# --- Actores (Definidos como Enums para fácil acceso) ---
class ActorTipo(Enum):
    CLIENTE = "Cliente"
    OPERADOR = "Operador"
    SISTEMA = "Sistema"

# --- Lógica de Penalizaciones (Basada en PDF1 y PDF2) ---
# Coeficientes que puedes cambiar para ver cómo se comporta el sistema
PENALIZACION_PICO = 0.30      # 30% de penalización en hora pico (PDF1)
INCENTIVO_VALLE = 0.15        # 15% de incentivo en hora valle (PDF2)
TASA_DECADENCIA_PRIORIDAD = 0.05 # Caída del 5% por tick si no se asigna (PDF3)

# --- Fórmulas Dinámicas (Aquí es donde juegas) ---
def calcular_penalizacion_tiempo(hora_del_dia: int) -> float:
    """
    Calcula un factor de penalización basado en la hora.
    EJEMPLO: Puedes cambiar esto por una función seno, una tabla, etc.
    Actual: Devuelve 1.0 para horas valle, (1 + PENALIZACION_PICO) para horas pico.
    """
    if hora_del_dia in HORAS_PICO:
        return 1.0 + PENALIZACION_PICO  # Ej: 1.3
    else:
        return 1.0 - INCENTIVO_VALLE  # Ej: 0.85

def calcular_incentivo_urgencia(tiempo_restante_horas: float) -> float:
    """
    Calcula un incentivo basado en la urgencia de la misión.
    EJEMPLO: Actual es una función exponencial. Podría ser lineal o logarítmica.
    """
    if tiempo_restante_horas <= 0:
        return float('inf')  # Ya pasó, prioridad infinita o muy alta
    # Mientras menos tiempo, mayor el incentivo (1/t)
    return 1.0 / (tiempo_restante_horas + 0.1)  # +0.1 para evitar división por cero

# --- Configuración de Actores Iniciales ---
ACTORES_INICIALES = [
    {"tipo": ActorTipo.CLIENTE, "nombre": "Cliente_A", "eficiencia": 1.0},
    {"tipo": ActorTipo.CLIENTE, "nombre": "Cliente_B", "eficiencia": 1.2}, # Más prioritario
    {"tipo": ActorTipo.OPERADOR, "nombre": "Operador_X", "eficiencia": 1.0},
    {"tipo": ActorTipo.OPERADOR, "nombre": "Operador_Y", "eficiencia": 0.8}, # Menos eficiente
    {"tipo": ActorTipo.SISTEMA, "nombre": "Sistema_Central", "eficiencia": 1.5},
]
