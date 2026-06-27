import pandas as pd

# --- 1. Rutas de los archivos de entrada (ajústalas si es necesario) --------
ARCHIVOS = {
    "remesas": "ingreso-de-divisas-por-c.csv",
    "imae":    "ndice-mensual-de-la-acti.csv",
    "ipc":     "ipc-totalndice-original2.csv",
    "tc":      "tipo-de-cambio-de-refere.csv",   # esta viene DIARIA
}
SALIDA = "datos_remesas_gt.csv"


def leer_serie(ruta: str) -> pd.DataFrame:
    """Lee un CSV del Banguat con columnas 'Fecha' y 'Valor'."""
    df = pd.read_csv(ruta, encoding="utf-8-sig")
    df.columns = [c.strip().lower() for c in df.columns]
    df["fecha"] = pd.to_datetime(df["fecha"], dayfirst=True)   # formato DD-MM-AAAA
    df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    return df.dropna(subset=["valor"])


def a_mensual(df: pd.DataFrame, nombre: str, agregacion: str = "last") -> pd.DataFrame:
    """Agrupa por año-mes. Para la serie diaria usa 'mean' (promedio mensual);
    para las mensuales 'last' simplemente toma el único dato del mes."""
    df = df.sort_values("fecha")
    anio_mes = df["fecha"].dt.to_period("M")
    periodo = df.groupby(anio_mes)["valor"].agg(agregacion)
    return periodo.to_frame(name=nombre)


def main() -> None:
    # --- 2 y 3. Cada serie a frecuencia mensual ----------------------------
    remesas = a_mensual(leer_serie(ARCHIVOS["remesas"]), "remesas", "last")
    imae    = a_mensual(leer_serie(ARCHIVOS["imae"]),    "imae",    "last")
    ipc     = a_mensual(leer_serie(ARCHIVOS["ipc"]),     "ipc",     "last")
    # El tipo de cambio es DIARIO -> se promedia dentro de cada mes:
    tc      = a_mensual(leer_serie(ARCHIVOS["tc"]),      "tc",      "mean")

    # --- 4. Unión por año-mes, recortada al periodo común ------------------
    datos = remesas.join([imae, ipc, tc], how="inner").sort_index()

    # --- 5. Formato de fecha estilo gretl (AAAA:MM) y exportación ----------
    datos = datos.reset_index()
    datos["obs"] = datos.iloc[:, 0].astype(str).str.replace("-", ":", regex=False)
    datos = datos[["obs", "remesas", "imae", "ipc", "tc"]]
    datos = datos.round({"remesas": 4, "imae": 4, "ipc": 4, "tc": 5})
    datos.to_csv(SALIDA, index=False)

    # --- Evidencia en consola ---------------------------------------------
    print(f"Archivo generado: {SALIDA}")
    print(f"Periodo: {datos['obs'].iloc[0]} a {datos['obs'].iloc[-1]}")
    print(f"Observaciones mensuales: {len(datos)}")
    print("\nPrimeras filas:")
    print(datos.head().to_string(index=False))


if __name__ == "__main__":
    main()