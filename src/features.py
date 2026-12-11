"""Ingenieria de caracteristicas temporales de ForestGuard."""

import numpy as np
import pandas as pd

CLAVES = ["provincia", "canton"]

METEOROLOGICAS = [
    "temperatura_media",
    "humedad_media",
    "precipitacion",
    "viento_max",
]

VARIABLES_NUMERICAS = [
    "temperatura_lag1",
    "humedad_lag1",
    "precipitacion_lag1",
    "viento_lag1",
    "temperatura_media_7d",
    "temperatura_media_30d",
    "humedad_media_7d",
    "humedad_media_30d",
    "precipitacion_acum_7d",
    "precipitacion_acum_30d",
    "viento_max_7d",
    "dias_secos_consecutivos",
    "mes_sin",
    "mes_cos",
    "dia_anio_sin",
    "dia_anio_cos",
    "latitud",
    "longitud",
]

VARIABLES_CATEGORICAS = ["provincia", "canton"]

VARIABLES_PREDICTORAS = (
    VARIABLES_NUMERICAS + VARIABLES_CATEGORICAS
)


def construir_caracteristicas(datos):
    """Genera variables usando clima anterior a la fecha objetivo."""

    requeridas = (
        CLAVES
        + METEOROLOGICAS
        + ["fecha", "latitud", "longitud"]
    )

    faltantes = sorted(set(requeridas) - set(datos.columns))

    if faltantes:
        raise ValueError(f"Columnas faltantes: {faltantes}")

    if datos.empty:
        raise ValueError("El conjunto de datos esta vacio.")

    df = datos.copy()

    df["fecha"] = pd.to_datetime(
        df["fecha"], errors="raise"
    )

    if df[CLAVES + ["fecha"]].isna().any().any():
        raise ValueError("Existen claves o fechas faltantes.")

    df = df.sort_values(
        CLAVES + ["fecha"]
    ).reset_index(drop=True)

    if df.duplicated(CLAVES + ["fecha"]).any():
        raise ValueError("Existen cantones-fechas duplicados.")

    columnas = METEOROLOGICAS + ["latitud", "longitud"]

    for columna in columnas:
        df[columna] = pd.to_numeric(
            df[columna], errors="raise"
        )

    if not np.isfinite(df[columnas].to_numpy()).all():
        raise ValueError("Existen valores numericos no finitos.")

    if not df["humedad_media"].between(0, 100).all():
        raise ValueError("Humedad fuera del rango permitido.")

    if df["precipitacion"].lt(0).any():
        raise ValueError("Precipitacion negativa.")

    if df["viento_max"].lt(0).any():
        raise ValueError("Velocidad de viento negativa.")

    grupos = df.groupby(CLAVES, sort=False)

    intervalos = grupos["fecha"].diff().dropna()

    if not intervalos.eq(pd.Timedelta(days=1)).all():
        raise ValueError("La serie temporal no es continua.")

    if grupos.size().lt(31).any():
        raise ValueError(
            "Cada canton requiere al menos 31 dias de datos."
        )

    # Observaciones del dia anterior.
    rezagos = {
        "temperatura_media": "temperatura_lag1",
        "humedad_media": "humedad_lag1",
        "precipitacion": "precipitacion_lag1",
        "viento_max": "viento_lag1",
    }

    for original, nueva in rezagos.items():
        df[nueva] = grupos[original].shift(1)

    # Ventanas historicas: nunca incluyen el dia objetivo.
    for dias in (7, 30):

        df[f"temperatura_media_{dias}d"] = (
            grupos["temperatura_media"].transform(
                lambda s: s.shift(1).rolling(
                    dias, min_periods=dias
                ).mean()
            )
        )

        df[f"humedad_media_{dias}d"] = (
            grupos["humedad_media"].transform(
                lambda s: s.shift(1).rolling(
                    dias, min_periods=dias
                ).mean()
            )
        )

        df[f"precipitacion_acum_{dias}d"] = (
            grupos["precipitacion"].transform(
                lambda s: s.shift(1).rolling(
                    dias, min_periods=dias
                ).sum()
            )
        )

    df["viento_max_7d"] = (
        grupos["viento_max"].transform(
            lambda s: s.shift(1).rolling(
                7, min_periods=7
            ).max()
        )
    )

    # Racha observada sin precipitacion hasta el dia anterior.
    def calcular_racha(serie):
        secos = serie.eq(0)
        bloques = (~secos).cumsum()
        return secos.groupby(bloques).cumsum().shift(1)

    df["dias_secos_consecutivos"] = (
        grupos["precipitacion"].transform(calcular_racha)
    )

    # Codificacion ciclica de la fecha objetivo.
    mes = df["fecha"].dt.month - 1
    dia = df["fecha"].dt.day_of_year - 1

    dias_anio = np.where(
        df["fecha"].dt.is_leap_year, 366, 365
    )

    df["mes_sin"] = np.sin(2 * np.pi * mes / 12)
    df["mes_cos"] = np.cos(2 * np.pi * mes / 12)

    df["dia_anio_sin"] = np.sin(
        2 * np.pi * dia / dias_anio
    )

    df["dia_anio_cos"] = np.cos(
        2 * np.pi * dia / dias_anio
    )

    # Excluir el periodo inicial sin suficiente historial.
    df = df.loc[
        grupos.cumcount().ge(30)
    ].reset_index(drop=True)

    if df[VARIABLES_PREDICTORAS].isna().any().any():
        raise ValueError("Caracteristicas con valores faltantes.")

    if not np.isfinite(
        df[VARIABLES_NUMERICAS].to_numpy()
    ).all():
        raise ValueError("Caracteristicas no finitas.")

    return df
