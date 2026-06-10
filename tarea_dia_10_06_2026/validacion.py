import logging
import pandas as pd

log = logging.getLogger(__name__)

# Valores categóricos permitidos según el dominio
VALORES_BECA = {"sí", "no", "si"}
VALORES_ACTIVIDADES = {0, 1, 2, 3, 4}   # cantidad de actividades
VALORES_APOYO_SOCIOFAMILIAR= {"bajo", "medio", "alto"}
VALORES_ABANDONO= {0, 1}             # 0=no abandona, 1=abandona


def validar(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    
    log.info("── Validación semántica iniciada ──")

    df = df.copy()
    df["_errores"] = ""

    # ── Validación 1: promedio_notas entre 0 y 10 ────────────────────────────
    mascara = ~df["promedio_notas"].between(0, 10)
    df.loc[mascara, "_errores"] += "promedio_notas fuera de rango [0-10]; "
    log.info(f"Semántica 1 — promedio_notas fuera de rango: {mascara.sum()} registros")

    # ── Validación 2: asistencia_porcentaje entre 0 y 100 ────────────────────
    mascara = ~df["asistencia_porcentaje"].between(0, 100)
    df.loc[mascara, "_errores"] += "asistencia_porcentaje fuera de rango [0-100]; "
    log.info(f"Semántica 2 — asistencia_porcentaje fuera de rango: {mascara.sum()} registros")

    # ── Validación 3: ingreso_familiar >= 0 ──────────────────────────────────
    mascara = df["ingreso_familiar"] < 0
    df.loc[mascara, "_errores"] += "ingreso_familiar negativo; "
    log.info(f"Semántica 3 — ingreso_familiar negativo: {mascara.sum()} registros")

    # ── Validación 4: beca en valores permitidos ──────────────────────────────
    mascara = ~df["beca"].str.lower().str.strip().isin(VALORES_BECA)
    df.loc[mascara, "_errores"] += "beca con valor no reconocido; "
    log.info(f"Semántica 4 — beca no reconocida: {mascara.sum()} registros")

    # ── Validación 5: actividades_extracurriculares en valores permitidos ─────
    mascara = ~df["actividades_extracurriculares"].isin(VALORES_ACTIVIDADES)
    df.loc[mascara, "_errores"] += "actividades_extracurriculares con valor no reconocido; "
    log.info(f"Semántica 5 — actividades no reconocidas: {mascara.sum()} registros")

    # ── Validación 6: horas_tarea >= 0 ───────────────────────────────────────
    mascara = df["horas_tarea"] < 0
    df.loc[mascara, "_errores"] += "horas_tarea negativa; "
    log.info(f"Semántica 6 — horas_tarea negativa: {mascara.sum()} registros")

    # ── Validación 7: materias_reprobadas >= 0 ────────────────────────────────
    mascara = df["materias_reprobadas"] < 0
    df.loc[mascara, "_errores"] += "materias_reprobadas negativa; "
    log.info(f"Semántica 7 — materias_reprobadas negativa: {mascara.sum()} registros")

    # ── Validación 8: apoyo_sociofamiliar en valores permitidos ───────────────
    mascara = ~df["apoyo_sociofamiliar"].str.lower().str.strip().isin(VALORES_APOYO_SOCIOFAMILIAR)
    df.loc[mascara, "_errores"] += "apoyo_sociofamiliar con valor no reconocido; "
    log.info(f"Semántica 8 — apoyo_sociofamiliar no reconocido: {mascara.sum()} registros")

    # ── Validación 9: abandono en valores permitidos ──────────────────────────
    mascara = ~df["abandono"].isin(VALORES_ABANDONO)
    df.loc[mascara, "_errores"] += "abandono con valor no reconocido; "
    log.info(f"Semántica 9 — abandono no reconocido: {mascara.sum()} registros")

    # ── Separación válidos / erróneos ─────────────────────────────────────────
    df_errores = df[df["_errores"] != ""].copy()
    df_validos  = df[df["_errores"] == ""].drop(columns=["_errores"])
    df_errores  = df_errores.rename(columns={"_errores": "motivo_error"})

    log.info(f"Registros válidos:  {len(df_validos)}")
    log.info(f"Registros erróneos: {len(df_errores)}")
    log.info("── Validación finalizada ──")

    return df_validos, df_errores