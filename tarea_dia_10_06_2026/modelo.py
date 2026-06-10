import logging
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix
 
log = logging.getLogger(__name__)
 
 
def modelar(df: pd.DataFrame) -> None:
    log.info("── Modelado iniciado ──")
    df = df.copy()
 
    # ── Paso 1: eliminar id ───────────────────────────────────────────────────
    df = df.drop(columns=["id"])
    log.info("✓ Paso 1: columna 'id' eliminada")
 
    # ── Paso 2: proporción de abandono ───────────────────────────────────────
    # abandono ya viene como 0/1 desde la limpieza, no hay que convertir
    log.info(f"✓ Paso 2: proporción de abandono:\n{df['abandono'].value_counts(normalize=True).to_string()}")
 
    # ── Paso 3: one-hot encoding para apoyo_sociofamiliar (3 categorías) ─────
    df = pd.get_dummies(df, columns=["apoyo_sociofamiliar"], drop_first=True)
    log.info("✓ Paso 3: one-hot encoding aplicado a 'apoyo_sociofamiliar'")
 
    # ── Paso 4: label encoding para beca (sí/no → 1/0) ───────────────────────
    # actividades_extracurriculares ya es numérica (0-4), no necesita encoding
    df["beca"] = df["beca"].str.lower().str.strip().map({"sí": 1, "si": 1, "no": 0})
    log.info("✓ Paso 4: label encoding aplicado a 'beca'")
 
    # ── Paso 5: separar X e y ────────────────────────────────────────────────
    X = df.drop(columns=["abandono"])
    y = df["abandono"]
    log.info(f"✓ Paso 5: X shape: {X.shape} | y shape: {y.shape}")
    log.info(f"  Variables predictoras: {list(X.columns)}")
 
    # ── Paso 6: train/test split (80/20) ─────────────────────────────────────
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )
    log.info(f"✓ Paso 6: Train: {len(X_train)} filas | Test: {len(X_test)} filas")
 
    # ── Paso 7: normalizar variables numéricas ────────────────────────────────
    # fit solo en train para no filtrar información del test al modelo
    columnas_numericas = [
        "promedio_notas",
        "asistencia_porcentaje",
        "ingreso_familiar",
        "horas_tarea",
        "materias_reprobadas",
    ]
    scaler = StandardScaler()
    X_train[columnas_numericas] = scaler.fit_transform(X_train[columnas_numericas])
    X_test[columnas_numericas]  = scaler.transform(X_test[columnas_numericas])
    log.info("✓ Paso 7: normalización aplicada (fit en train, transform en ambos)")
 
    # ── Paso 8: entrenar modelo ───────────────────────────────────────────────
    modelo = LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)
    modelo.fit(X_train, y_train)
    log.info("✓ Paso 8: modelo entrenado")
 
    # ── Paso 9: predecir y evaluar ────────────────────────────────────────────
    y_pred = modelo.predict(X_test)
 
    print("\n" + "="*60)
    print("MATRIZ DE CONFUSIÓN")
    print("="*60)
    cm = confusion_matrix(y_test, y_pred)
    print(f"""
                 Predicho NO  Predicho SÍ
    Real NO   :     {cm[0][0]:>5}        {cm[0][1]:>5}
    Real SÍ   :     {cm[1][0]:>5}        {cm[1][1]:>5}
 
    Verdaderos negativos  (TN): {cm[0][0]}  → predijo NO  y era NO
    Falsos positivos      (FP): {cm[0][1]}  → predijo SÍ  y era NO  (falsa alarma)
    Falsos negativos      (FN): {cm[1][0]}  → predijo NO  y era SÍ  ← el peor error
    Verdaderos positivos  (TP): {cm[1][1]}  → predijo SÍ  y era SÍ
    """)
 
    print("="*60)
    print("MÉTRICAS DE CLASIFICACIÓN")
    print("="*60)
    print(classification_report(y_test, y_pred, target_names=["No abandona", "Abandona"]))
 
    # ── Paso 10: variables más influyentes ────────────────────────────────────
    coeficientes = pd.Series(modelo.coef_[0], index=X.columns)
    coeficientes = coeficientes.reindex(coeficientes.abs().sort_values(ascending=False).index)
 
    print("="*60)
    print("VARIABLES MÁS INFLUYENTES (coeficientes)")
    print("="*60)
    print(coeficientes.to_string())
    print("\n  (+) aumenta riesgo de abandono")
    print("  (-) disminuye riesgo de abandono")
 
    log.info("── Modelado finalizado ──")
 