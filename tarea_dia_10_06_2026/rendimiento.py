import time
import psutil
import os
import logging
import pandas as pd
from dataclasses import dataclass, field
from typing import Callable, Any

log = logging.getLogger(__name__)


@dataclass
class MetricasEtapa:
    nombre:       str
    tiempo_seg:   float = 0.0
    cpu_pct:      float = 0.0
    ram_inicio_mb: float = 0.0
    ram_fin_mb:   float = 0.0
    error:        str   = ""

    @property
    def ram_delta_mb(self) -> float:
        return self.ram_fin_mb - self.ram_inicio_mb


def medir_etapa(nombre: str, func: Callable, *args, **kwargs) -> tuple[Any, MetricasEtapa]:
    """
    Ejecuta func(*args, **kwargs) midiendo tiempo, CPU y RAM.
    Retorna (resultado, MetricasEtapa).
    """
    proceso = psutil.Process(os.getpid())

    ram_inicio = proceso.memory_info().rss / 1_048_576      # bytes → MB
    cpu_antes  = proceso.cpu_percent(interval=None)         # primera lectura (descartada)

    t0 = time.perf_counter()
    error_msg = ""
    resultado = None

    try:
        resultado = func(*args, **kwargs)
    except Exception as e:
        error_msg = str(e)
        log.error(f"[{nombre}] Error: {e}")

    t1 = time.perf_counter()

    cpu_pct  = proceso.cpu_percent(interval=None)
    ram_fin  = proceso.memory_info().rss / 1_048_576

    m = MetricasEtapa(
        nombre        = nombre,
        tiempo_seg    = round(t1 - t0, 4),
        cpu_pct       = round(cpu_pct, 2),
        ram_inicio_mb = round(ram_inicio, 2),
        ram_fin_mb    = round(ram_fin, 2),
        error         = error_msg,
    )

    log.info(
        f"[{nombre}] tiempo={m.tiempo_seg}s | "
        f"CPU={m.cpu_pct}% | "
        f"RAM {m.ram_inicio_mb}→{m.ram_fin_mb} MB (Δ{m.ram_delta_mb:+.2f} MB)"
        + (f" | ERROR: {m.error}" if m.error else "")
    )

    return resultado, m


def resumen_metricas(metricas: list[MetricasEtapa]) -> pd.DataFrame:
    """Convierte la lista de métricas en un DataFrame para análisis."""
    filas = []
    for m in metricas:
        filas.append({
            "Etapa":           m.nombre,
            "Tiempo (s)":      m.tiempo_seg,
            "CPU (%)":         m.cpu_pct,
            "RAM inicio (MB)": m.ram_inicio_mb,
            "RAM fin (MB)":    m.ram_fin_mb,
            "Δ RAM (MB)":      round(m.ram_delta_mb, 2),
            "Error":           m.error if m.error else "—",
        })
    return pd.DataFrame(filas)
