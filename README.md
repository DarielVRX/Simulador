# Simulador de Optimización de Rutas con Penalizaciones e Incentivos

Este proyecto es un entorno de pruebas para visualizar y experimentar con lógica de asignación de tareas basada en prioridad dinámica. El sistema está influenciado por factores temporales como **horas pico (penalización)**, **horas valle (incentivo)** y **urgencia por tiempo restante (decadencia)**.

## Conceptos Clave (Basado en los PDFs adjuntos)

1.  **Hora Pico (PDF1):** Durante ciertas horas del día, la prioridad de las misiones se penaliza (aumenta su coste o dificultad). En el simulador, esto se traduce en un multiplicador > 1.
2.  **Hora Valle (PDF2):** Durante horas de baja demanda, se aplica un incentivo (la prioridad efectiva disminuye, haciendo más atractiva la misión). En el simulador, es un multiplicador < 1.
3.  **Decadencia de Prioridad (PDF3):** Si una misión no se asigna, su urgencia aumenta con el tiempo. Esto está modelado por una función que incrementa la prioridad a medida que se acerca la fecha límite.

## Estructura del Proyecto

*   `src/config.py`: **Archivo más importante para experimentar**. Aquí defines:
    *   Las horas consideradas pico.
    *   Las constantes de penalización (`PENALIZACION_PICO`) e incentivo (`INCENTIVO_VALLE`).
    *   La **función `calcular_penalizacion_tiempo`** (puedes cambiarla por una función senoidal, logarítmica, etc.).
    *   La **función `calcular_incentivo_urgencia`** (puedes cambiar cómo crece la urgencia).
    *   Los actores iniciales y su eficiencia.
*   `src/priority_engine.py`: Implementa las fórmulas de los PDFs. No necesitas tocarlo a menos que quieras cambiar la lógica fundamental.
*   `src/engine.py`: El corazón de la simulación. Controla el tiempo (ticks) y el flujo de asignación.
*   `logs/simulacion.log`: Archivo de registro detallado. **Aquí puedes ver paso a paso cómo se calcularon las prioridades y por qué se asignó cada misión.**

## Cómo Empezar a Experimentar

### 1. Instalación
Asegúrate de tener Python 3.8+ y ejecuta:
```bash
pip install -r requirements.txt
