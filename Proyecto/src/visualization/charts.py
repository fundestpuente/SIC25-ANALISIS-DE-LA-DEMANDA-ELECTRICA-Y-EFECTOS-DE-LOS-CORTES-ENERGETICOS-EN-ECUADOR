"""
Visualizaciones avanzadas para análisis energético
Incluye: mapa de calor, series temporales comparativas, gráfico de impacto económico
"""

import os
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd
try:
    # intentar import como paquete
    from visualization.prepare_charts_data import prepare_charts_data
except Exception:
    # fallback: ajustar sys.path para permitir ejecución directamente desde src/visualization
    import sys
    this_dir = os.path.dirname(__file__)
    src_dir = os.path.abspath(os.path.join(this_dir, '..'))
    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)
    from prepare_charts_data import prepare_charts_data

# Cargar datos al importar el módulo (puedes cambiar save_exports=True para crear CSVs)
outs = prepare_charts_data(save_exports=False)
df_mapa_calor = outs['df_mapa_calor']
df_antes = outs['df_antes']
df_durante = outs['df_durante']
df_despues = outs['df_despues']
df_facturacion = outs['df_facturacion']

def crear_mapa_calor_consumo(datos, region_col='region', tiempo_col='fecha', consumo_col='consumo', save_path: str = None):
    """
    Mapa de calor: región vs tiempo vs consumo
    """
    # Trabajar con una copia
    df = datos.copy()

    # Asegurar que la columna de tiempo sea datetime; si es así, agrupar por mes para etiquetas más limpias
    try:
        df[tiempo_col] = pd.to_datetime(df[tiempo_col], errors='coerce')
    except Exception:
        # si no se puede convertir, dejar tal cual
        pass

    if pd.api.types.is_datetime64_any_dtype(df[tiempo_col]):
        # crear columna mensual (timestamp al primer día del mes) para ordenar correctamente
        df['_periodo_mes'] = df[tiempo_col].dt.to_period('M').dt.to_timestamp()
        col_time = '_periodo_mes'
    else:
        col_time = tiempo_col

    tabla = df.pivot_table(index=region_col, columns=col_time, values=consumo_col, aggfunc='sum')

    # Ordenar columnas cronológicamente si son datetimes
    try:
        cols_sorted = sorted(tabla.columns)
        tabla = tabla.reindex(columns=cols_sorted)
    except Exception:
        pass

    plt.figure(figsize=(12, 6))
    ax = sns.heatmap(tabla, cmap='YlGnBu', annot=False)
    plt.title('Mapa de calor de consumo energético')
    plt.xlabel('Fecha')
    plt.ylabel('Región')

    # Formatear etiquetas del eje x: usar YYYY-MM para mayor legibilidad
    xticks = tabla.columns
    labels = []
    for c in xticks:
        try:
            # si la columna es un Timestamp o Period
            if hasattr(c, 'strftime'):
                labels.append(c.strftime('%Y-%m'))
            else:
                ts = pd.to_datetime(c, errors='coerce')
                if pd.isna(ts):
                    labels.append(str(c))
                else:
                    labels.append(ts.strftime('%Y-%m'))
        except Exception:
            labels.append(str(c))

    ax.set_xticklabels(labels, rotation=45, ha='right')
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150)
        plt.close()
    else:
        plt.show()


def crear_serie_temporal_comparativa(antes, durante, despues, fecha_col='fecha', consumo_col='consumo', save_path: str = None):
    """
    Serie temporal comparando los 3 períodos
    """
    plt.figure(figsize=(14, 6))
    plt.plot(antes[fecha_col], antes[consumo_col], label='Antes de cortes')
    plt.plot(durante[fecha_col], durante[consumo_col], label='Durante cortes')
    plt.plot(despues[fecha_col], despues[consumo_col], label='Después de cortes')
    plt.title('Serie temporal de consumo energético')
    plt.xlabel('Fecha')
    plt.ylabel('Consumo (MWh)')
    plt.legend()
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150)
        plt.close()
    else:
        plt.show()


def crear_grafico_impacto_economico(datos_facturacion, region_col='region', impacto_col='impacto_economico', save_path: str = None):
    """
    Impacto económico por región
    """
    resumen = datos_facturacion.groupby(region_col)[impacto_col].sum().sort_values(ascending=False)
    plt.figure(figsize=(10, 6))
    resumen.plot(kind='bar', color='tomato')
    plt.title('Impacto económico por región')
    plt.xlabel('Región')
    plt.ylabel('Impacto económico (USD)')
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150)
        plt.close()
    else:
        plt.show()

heatmap = crear_mapa_calor_consumo
serie_temporal = crear_serie_temporal_comparativa
grafico_impacto = crear_grafico_impacto_economico

# Visualizaciones avanzadas generadas exitosamente
print("Visualizaciones avanzadas generadas exitosamente")

# Asegúrate de que estos DataFrames estén definidos en tu entorno antes de ejecutar este script:
# df_mapa_calor, df_antes, df_durante, df_despues, df_facturacion

try:
    crear_mapa_calor_consumo(df_mapa_calor)
except Exception as e:
    print("[ERROR] No se pudo mostrar el mapa de calor:", e)

try:
    crear_serie_temporal_comparativa(df_antes, df_durante, df_despues)
except Exception as e:
    print("[ERROR] No se pudo mostrar la serie temporal:", e)

try:
    crear_grafico_impacto_economico(df_facturacion)
except Exception as e:
    print("[ERROR] No se pudo mostrar el gráfico de impacto económico:", e)


def socioeconomica_series_temporales(df_series, export_path=None):
    """
    Series temporales de Empleo y Desempleo (2024–2025).
    df_series: DataFrame con índices = indicadores (empleo/desempleo), columnas = periodos
    """
    import matplotlib.pyplot as plt
    import seaborn as sns

    plt.figure(figsize=(10,6))
    sns.lineplot(data=df_series.T, markers=True, dashes=False)
    plt.title("Evolución Empleo vs Desempleo (2024–2025)", fontsize=14)
    plt.xlabel("Periodo")
    plt.ylabel("Valor promedio")
    plt.legend(title="Indicador")
    plt.grid(True, linestyle="--", alpha=0.6)

    if export_path:
        plt.savefig(export_path, dpi=120, bbox_inches="tight")
    else:
        plt.show()

def socioeconomica_apilado(df_series, export_path=None):
    """
    Barras apiladas de Empleo vs Desempleo.
    df_series: DataFrame de series trimestrales (empleo/desempleo).
    """
    import matplotlib.pyplot as plt

    df_plot = df_series.T  # periodos en filas
    df_plot.plot(kind="bar", stacked=True, figsize=(12,6), colormap="Paired")

    plt.title("Empleo vs Desempleo (2024–2025)", fontsize=14)
    plt.xlabel("Periodo")
    plt.ylabel("Valor promedio")
    plt.legend(title="Indicador", bbox_to_anchor=(1.05,1), loc="upper left")

    if export_path:
        plt.savefig(export_path, dpi=120, bbox_inches="tight")
    else:
        plt.show()


def socioeconomica_brecha_genero(df_sexo, export_path=None):
    """
    Brecha de género (hombres - mujeres) en Empleo.
    df_sexo: DataFrame segmentado por sexo con columnas = ["indicador_simplificado","periodo","hombre","mujer"]
    """
    import matplotlib.pyplot as plt

    # Filtrar solo empleo
    df_empleo = df_sexo[df_sexo["indicador_simplificado"]=="empleo"].copy()
    df_empleo["brecha"] = df_empleo["hombre"] - df_empleo["mujer"]

    plt.figure(figsize=(10,6))
    plt.plot(df_empleo["periodo"], df_empleo["brecha"], marker="o", color="red")
    plt.axhline(0, linestyle="--", color="gray", alpha=0.7)
    plt.title("Brecha de género en Empleo (Hombre - Mujer)", fontsize=14)
    plt.xlabel("Periodo")
    plt.ylabel("Diferencia hombres - mujeres")

    if export_path:
        plt.savefig(export_path, dpi=120, bbox_inches="tight")
    else:
        plt.show()

def socioeconomica_heatmap_desempleo(df_sexo, export_path=None):
    """
    Heatmap de Desempleo por sexo y periodo.
    df_sexo: DataFrame segmentado por sexo con columnas = ["indicador_simplificado","periodo","hombre","mujer"]
    """
    import matplotlib.pyplot as plt
    import seaborn as sns
    import pandas as pd

    # Filtrar desempleo
    df_desemp = df_sexo[df_sexo["indicador_simplificado"]=="desempleo"].copy()

    # Pivot para heatmap
    pivot = df_desemp.set_index("periodo")[["hombre","mujer"]]

    plt.figure(figsize=(8,5))
    sns.heatmap(pivot.T, annot=True, fmt=".1f", cmap="Reds", cbar=True)
    plt.title("Mapa de calor - Desempleo por sexo (2024–2025)", fontsize=14)
    plt.xlabel("Periodo")
    plt.ylabel("Sexo")

    if export_path:
        plt.savefig(export_path, dpi=120, bbox_inches="tight")
    else:
        plt.show()


def socioeconomica_barras_agrupadas_area(df_area, export_path=None):
    """
    Barras agrupadas de Empleo vs Desempleo por Área (Urbano/Rural).
    df_area: DataFrame con columnas = ["indicador_simplificado","periodo","area_urbano","area_rural"]
    """
    import matplotlib.pyplot as plt
    import numpy as np

    # Normalizar nombres
    df_area = df_area.rename(columns=lambda x: str(x).strip().lower())

    if not {"area_rural","area_urbano","indicador_simplificado","periodo"}.issubset(df_area.columns):
        print("❌ Columnas disponibles en df_area:", df_area.columns.tolist())
        return

    periodos = df_area["periodo"].unique()
    x = np.arange(len(periodos))
    ancho = 0.2  # más pequeño para que entren 4 barras

    plt.figure(figsize=(14,7))

    # --- Empleo ---
    empleo = df_area[df_area["indicador_simplificado"]=="empleo"]
    plt.bar(x - ancho*1.5, empleo["area_urbano"], width=ancho, label="Empleo Urbano", color="green")
    plt.bar(x - ancho*0.5, empleo["area_rural"], width=ancho, label="Empleo Rural", color="darkgreen")

    # --- Desempleo ---
    desempleo = df_area[df_area["indicador_simplificado"]=="desempleo"]
    plt.bar(x + ancho*0.5, desempleo["area_urbano"], width=ancho, label="Desempleo Urbano", color="blue")
    plt.bar(x + ancho*1.5, desempleo["area_rural"], width=ancho, label="Desempleo Rural", color="red")

    # --- Configuración ---
    plt.title("Empleo vs Desempleo por Área (Urbano/Rural)", fontsize=14)
    plt.xlabel("Periodo")
    plt.ylabel("Valor promedio")
    plt.xticks(x, periodos, rotation=45)
    plt.legend()
    plt.tight_layout()

    if export_path:
        plt.savefig(export_path, dpi=120, bbox_inches="tight")
        plt.close()
    else:
        plt.show()


def socioeconomica_heatmap_sexo(df_sexo, export_path=None):
    """
    Heatmap de Empleo/Desempleo por sexo (Hombre/Mujer).
    df_sexo: DataFrame con columnas = ["indicador_simplificado","periodo","sexo_hombre","sexo_mujer"]
    """
    import matplotlib.pyplot as plt
    import seaborn as sns

    # Normalizar nombres
    df_sexo = df_sexo.rename(columns=lambda x: str(x).strip().lower())

    if not {"sexo_hombre","sexo_mujer"}.issubset(df_sexo.columns):
        print("❌ Columnas disponibles en df_sexo:", df_sexo.columns.tolist())
        return

    pivot = df_sexo.set_index("periodo")[["sexo_hombre","sexo_mujer"]]

    plt.figure(figsize=(10,6))
    sns.heatmap(pivot.T, annot=True, fmt=".1f", cmap="YlOrBr", cbar=True)

    plt.title("Mapa de calor - Empleo/Desempleo por Sexo (2024–2025)", fontsize=14)
    plt.xlabel("Periodo")
    plt.ylabel("Sexo")

    if export_path:
        plt.savefig(export_path, dpi=120, bbox_inches="tight")
        plt.close()
    else:
        plt.show()


def socioeconomica_barras_sexo(df_sexo, export_path=None):
    """
    Barras agrupadas de Empleo/Desempleo por Sexo.
    df_sexo: DataFrame con columnas = ["indicador_simplificado","periodo","sexo_hombre","sexo_mujer"]
    """
    import matplotlib.pyplot as plt
    import numpy as np

    df = df_sexo.rename(columns=lambda x: str(x).strip().lower())

    if not {"sexo_hombre","sexo_mujer"}.issubset(df.columns):
        print("❌ Columnas disponibles en df:", df.columns.tolist())
        return

    periodos = df["periodo"].unique()
    indicadores = df["indicador_simplificado"].unique()
    x = np.arange(len(periodos))
    ancho = 0.35

    plt.figure(figsize=(12,6))

    for i, indicador in enumerate(indicadores):
        subset = df[df["indicador_simplificado"] == indicador]
        
        plt.bar(x - ancho/2 + i*ancho,
                subset["sexo_hombre"],
                width=ancho,
                label=f"{indicador.capitalize()} Hombres")

        plt.bar(x + ancho/2 + i*ancho,
                subset["sexo_mujer"],
                width=ancho,
                label=f"{indicador.capitalize()} Mujeres")

    plt.title("Empleo y Desempleo por Sexo (2024–2025)", fontsize=14)
    plt.xlabel("Periodo")
    plt.ylabel("Valor promedio")
    plt.xticks(x, periodos, rotation=45)
    plt.legend()
    plt.tight_layout()

    if export_path:
        plt.savefig(export_path, dpi=120, bbox_inches="tight")
        plt.close()
    else:
        plt.show()

def socioeconomica_series_sexo(df_sexo, export_path=None):
    """
    Series temporales de Empleo/Desempleo por Sexo.
    df_sexo: DataFrame con columnas = ["indicador_simplificado","periodo","sexo_hombre","sexo_mujer"]
    """
    import matplotlib.pyplot as plt

    df = df_sexo.rename(columns=lambda x: str(x).strip().lower())

    if not {"sexo_hombre","sexo_mujer"}.issubset(df.columns):
        print("❌ Columnas disponibles en df:", df.columns.tolist())
        return

    plt.figure(figsize=(12,6))

    for indicador in df["indicador_simplificado"].unique():
        subset = df[df["indicador_simplificado"] == indicador]
        plt.plot(subset["periodo"], subset["sexo_hombre"], marker="o", label=f"{indicador.capitalize()} Hombres")
        plt.plot(subset["periodo"], subset["sexo_mujer"], marker="x", linestyle="--", label=f"{indicador.capitalize()} Mujeres")

    plt.title("Evolución Empleo/Desempleo por Sexo (2024–2025)", fontsize=14)
    plt.xlabel("Periodo")
    plt.ylabel("Valor promedio")
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.tight_layout()

    if export_path:
        plt.savefig(export_path, dpi=120, bbox_inches="tight")
        plt.close()
    else:
        plt.show()


def run_and_save_all(series=None, segmentacion=None, export_dir: str | None = None, prefix: str = ''):

    """Genera todas las gráficas en orden y las guarda como PNGs en `export_dir`.

    Si export_dir es None, se usa `Proyecto/data/exports/charts/images`.
    """
    # Determinar project_root (subir dos niveles desde src/visualization -> Proyecto)
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    if export_dir is None:
        export_dir = os.path.join(project_root, 'data', 'exports', 'charts', 'images')

    os.makedirs(export_dir, exist_ok=True)

    # Nombres de archivo con timestamp
    ts = pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')
    heatmap_path = os.path.join(export_dir, f"{prefix}heatmap_{ts}.png")
    serie_path = os.path.join(export_dir, f"{prefix}serie_temporal_{ts}.png")
    impacto_path = os.path.join(export_dir, f"{prefix}impacto_{ts}.png")


    print(f"Guardando imágenes en: {export_dir}")

    # Llamar a las funciones de plotting con save_path
    try:
        crear_mapa_calor_consumo(df_mapa_calor, save_path=heatmap_path)
        print(f"[OK] Heatmap guardado: {heatmap_path}")
    except Exception as e:
        print("[ERROR] al crear/guardar heatmap:", e)

    try:
        crear_serie_temporal_comparativa(df_antes, df_durante, df_despues, save_path=serie_path)
        print(f"[OK] Serie temporal guardada: {serie_path}")
    except Exception as e:
        print("[ERROR] al crear/guardar serie temporal:", e)

    try:
        crear_grafico_impacto_economico(df_facturacion, save_path=impacto_path)
        print(f"[OK] Gráfico impacto guardado: {impacto_path}")
    except Exception as e:
        print("[ERROR] al crear/guardar gráfico de impacto:", e)


def run_and_save_socio(series=None, segmentacion=None, export_dir: str | None = None, prefix: str = ''):
    """Genera todas las gráficas socioeconómicas y las guarda como PNGs."""
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    if export_dir is None:
        export_dir = os.path.join(project_root, 'data', 'exports', 'charts', 'images')

    os.makedirs(export_dir, exist_ok=True)

    ts = pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')
    socio_series_path = os.path.join(export_dir, f"{prefix}socio_series_{ts}.png")
    socio_apilado_path = os.path.join(export_dir, f"{prefix}socio_apilado_{ts}.png")
    socio_area_path = os.path.join(export_dir, f"{prefix}socio_area_{ts}.png")
    socio_heatmap_path = os.path.join(export_dir, f"{prefix}socio_heatmap_{ts}.png")
    socio_heatmap_sexo_path = os.path.join(export_dir, f"{prefix}socio_heatmap_sexo_{ts}.png")
    socio_barras_sexo_path = os.path.join(export_dir, f"{prefix}socio_barras_sexo_{ts}.png")
    socio_series_sexo_path = os.path.join(export_dir, f"{prefix}socio_series_sexo_{ts}.png")

    print(f"Guardando imágenes socioeconómicas en: {export_dir}")

    try:
        if series is not None:
            socioeconomica_series_temporales(series, export_path=socio_series_path)
            socioeconomica_apilado(series, export_path=socio_apilado_path)
            print("[OK] Serie y apilado socioeconómicos guardados")
    except Exception as e:
        print("[ERROR] en series/apilado socioeconómico:", e)

    if isinstance(segmentacion, dict) and segmentacion.get("area") is not None:
        socioeconomica_barras_agrupadas_area(segmentacion["area"], export_path=socio_area_path)
        print(f"[OK] Barras agrupadas área guardadas: {socio_area_path}")
    else:
        print("⚠️ No se encontró data para área")

    if isinstance(segmentacion, dict) and segmentacion.get("sexo") is not None:
        socioeconomica_heatmap_sexo(segmentacion["sexo"], export_path=socio_heatmap_sexo_path)
        socioeconomica_barras_sexo(segmentacion["sexo"], export_path=socio_barras_sexo_path)
        socioeconomica_series_sexo(segmentacion["sexo"], export_path=socio_series_sexo_path)
        print(f"[OK] Gráficas por sexo guardadas: {socio_heatmap_sexo_path}, {socio_barras_sexo_path}, {socio_series_sexo_path}")
    else:
        print("⚠️ No se encontró data para sexo")


if __name__ == '__main__':
    # Guardar todas las gráficas en exports
    run_and_save_all()