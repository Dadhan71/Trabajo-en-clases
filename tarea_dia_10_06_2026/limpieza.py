import logging
import pandas as pd
from ingesta import COLUMNAS_ESPERADAS

log = logging.getLogger(__name__)

def limpiar(df: pd.DataFrame) -> pd.DataFrame:

    log.info("── Limpieza iniciada ──")
    df = df.copy()

    log.info(f"Shape inicial: {df.shape}")
    log.info(f"Nulos por columna:\n{df.isnull().sum().to_string()}")
    log.info(f"Filas duplicadas: {df.duplicated().sum()}")

    COLUMNAS = {
        'id':                            {'tipo': 'str',     'accion': 'drop',   'dedup': True},
        'promedio_notas':                {'tipo': 'numeric', 'accion': 'median', 'dedup': False},
        'asistencia_porcentaje':         {'tipo': 'numeric', 'accion': 'median', 'dedup': False},
        'ingreso_familiar':              {'tipo': 'numeric', 'accion': 'median', 'dedup': False},
        'beca':                          {'tipo': 'str',     'accion': 'mode',   'dedup': False},
        'actividades_extracurriculares': {'tipo': 'numeric', 'accion': 'mode',   'dedup': False},  # ← numeric
        'horas_tarea':                   {'tipo': 'numeric', 'accion': 'median', 'dedup': False},
        'materias_reprobadas':           {'tipo': 'numeric', 'accion': 'median', 'dedup': False},
        'apoyo_sociofamiliar':           {'tipo': 'str',     'accion': 'mode',   'dedup': False},
        'abandono':                      {'tipo': 'numeric', 'accion': 'drop',   'dedup': False},  # ← numeric
    }

    columnas_a_limpiar = {
        col: cfg
        for col, cfg in COLUMNAS.items()
        if col in COLUMNAS_ESPERADAS
    }

    for col, cfg in columnas_a_limpiar.items():
        if col not in df.columns:
            log.warning(f"{col} — esperada pero ausente en el DataFrame, se omite")
            continue

        tipo   = cfg['tipo']
        accion = cfg['accion']

        if tipo == 'str':
            df[col] = df[col].astype(str).str.strip().replace('', pd.NA)

        elif tipo == 'numeric':
            df[col] = pd.to_numeric(
                df[col].astype(str).str.strip().replace('', pd.NA),
                errors='coerce'
            )

        elif tipo == 'datetime':
            df[col] = pd.to_datetime(df[col], errors='coerce')

        nulos = df[col].isnull().sum()

        if accion == 'drop':
            antes = len(df)
            df.dropna(subset=[col], inplace=True)
            log.info(f"{col} ({tipo}) — eliminadas {antes - len(df)} filas nulas/inválidas")

        elif accion == 'median':
            df[col] = df[col].fillna(df[col].median())
            log.info(f"{col} ({tipo}) — imputadas {nulos} filas con la mediana")

        elif accion == 'mode':
            df[col] = df[col].fillna(df[col].mode().iloc[0])
            log.info(f"{col} ({tipo}) — imputadas {nulos} filas con la moda")

        elif accion == 'keep':
            log.info(f"{col} ({tipo}) — {nulos} nulos conservados (accion=keep)")

    claves_dedup = [
        c for c, cfg in columnas_a_limpiar.items()
        if cfg.get('dedup') and c in df.columns
    ]
    if claves_dedup:
        antes = len(df)
        df.drop_duplicates(subset=claves_dedup, inplace=True)
        log.info(f"duplicados — eliminadas {antes - len(df)} filas por clave(s) {claves_dedup}")

    df.reset_index(drop=True, inplace=True)
    log.info(f"Shape final: {df.shape}")
    log.info("── Limpieza finalizada ──")

    return df
