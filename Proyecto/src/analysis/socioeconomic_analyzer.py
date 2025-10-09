import pandas as pd

class SocioeconomicAnalyzer:
    def __init__(self, socio_df: pd.DataFrame):
        self.df = socio_df.copy()
        self.df.columns = self.df.columns.str.lower().str.strip()

        # Normalizar nombres de indicadores
        self.df["indicadores"] = (
            self.df["indicadores"]
            .astype(str)
            .str.strip()
            .str.lower()
        )

        print(f"✅ SocioeconomicAnalyzer inicializado con {len(self.df)} registros")
        print("🔎 Valores únicos en indicadores detectados:")
        print(self.df["indicadores"].unique()[:20])

    # 🔹 Agrupar subcategorías en "empleo" y "desempleo"
    def _agrupar_indicadores(self, df):
        def mapear(ind):
            if "empleo" in ind and "desempleo" not in ind:
                return "empleo"
            elif "desempleo" in ind:
                return "desempleo"
            else:
                return None
        df = df.copy()
        df["indicador_simplificado"] = df["indicadores"].apply(mapear)
        return df[df["indicador_simplificado"].notna()]

    # =====================================================
    # 1️⃣ SERIES TRIMESTRALES (2024-2025)
    # =====================================================
    def construir_series_trimestrales(self):
        df = self._agrupar_indicadores(self.df)

        df["trimestre"] = df["trimestre"].astype(str).str.replace("–", "-").str.replace(" ", "")
        df["trimestre_num"] = (
            df["trimestre"]
            .str.extract(r"([IVX]+)", expand=False)
            .replace({"I": 1, "II": 2, "III": 3, "IV": 4})
            .astype(float)
        )
        df["periodo"] = df["anio"].astype(str) + "-Q" + df["trimestre_num"].astype(int).astype(str)

        periodos_interes = ["2024-Q1","2024-Q2","2024-Q3","2024-Q4","2025-Q1","2025-Q2"]
        df = df[df["periodo"].isin(periodos_interes)]

        series = (
            df.groupby(["indicador_simplificado","periodo"])["valor"]
            .mean()
            .reset_index()
            .pivot(index="indicador_simplificado", columns="periodo", values="valor")
            .round(2)
        )

        print("\n📊 SERIES TRIMESTRALES (2024–2025) - EMPLEO / DESEMPLEO:")
        print(series.to_string())
        return series

    # =====================================================
    # 2️⃣ SEGMENTACIÓN POR VARIABLES
    # =====================================================
    def segmentar_por_variables(self):
        df = self._agrupar_indicadores(self.df)
        df = df[df["anio"].astype(str).isin(["2024","2025"])]

        # Normalizar trimestre
        df["trimestre"] = df["trimestre"].astype(str).str.replace("–", "-").str.replace(" ", "")
        df["trimestre_num"] = (
            df["trimestre"]
            .str.extract(r"([IVX]+)", expand=False)
            .replace({"I": 1,"II": 2,"III": 3,"IV": 4})
            .astype(float)
        )
        df["periodo"] = df["anio"].astype(str) + "-Q" + df["trimestre_num"].astype(int).astype(str)

        # Lista fija de periodos hasta 2025-Q2
        periodos_interes = ["2024-Q1","2024-Q2","2024-Q3","2024-Q4","2025-Q1","2025-Q2"]

        def segmentar_por(dimensiones, nombre):
            cat = [c for c in df["categoria"].unique() if any(x in str(c).lower() for x in dimensiones)]
            if not cat:
                print(f"⚠️ No se detectaron columnas para {nombre}.")
                return None

            temp = (
                df[df["categoria"].isin(cat)]
                .groupby(["indicador_simplificado","periodo","categoria"])["valor"]
                .mean()
                .reset_index()
                .pivot(index=["indicador_simplificado","periodo"], columns="categoria", values="valor")
            )

            # Reindexar para que aparezcan TODOS los periodos
            temp = temp.reset_index()
            temp["periodo"] = pd.Categorical(temp["periodo"], categories=periodos_interes, ordered=True)
            temp = temp.sort_values(["indicador_simplificado","periodo"])

            print(f"\n📈 SEGMENTACIÓN POR {nombre.upper()} (Empleo / Desempleo):")
            print(temp)
            return temp

        segmentar_por(["urbano","rural"], "área")
        segmentar_por(["hombre","mujer"], "sexo")

    # =====================================================
    # 3️⃣ COMPARACIÓN CRISIS VS RECUPERACIÓN
    # =====================================================
    def comparar_crisis_vs_recuperacion(self):
        df = self._agrupar_indicadores(self.df)
        df = df[df["anio"].astype(str).isin(["2024","2025"])]

        df["trimestre"] = df["trimestre"].astype(str).str.replace("–", "-").str.replace(" ", "")
        df["trimestre_num"] = (
            df["trimestre"]
            .str.extract(r"([IVX]+)", expand=False)
            .replace({"I": 1,"II": 2,"III": 3,"IV": 4})
            .astype(float)
        )

        crisis = df[(df["anio"]=="2024") & (df["trimestre_num"].isin([3,4]))]
        recuperacion = df[(df["anio"]=="2025") & (df["trimestre_num"].isin([1,2]))]

        prom_crisis = crisis.groupby("indicador_simplificado")["valor"].mean()
        prom_recup = recuperacion.groupby("indicador_simplificado")["valor"].mean()

        comparacion = pd.DataFrame({
            "Prom. Crisis (Q3-Q4 2024)": prom_crisis,
            "Prom. Recuperación (Q1-Q2 2025)": prom_recup
        }).dropna()

        comparacion["Δ"] = comparacion["Prom. Recuperación (Q1-Q2 2025)"] - comparacion["Prom. Crisis (Q3-Q4 2024)"]
        comparacion["Δ %"] = (comparacion["Δ"] / comparacion["Prom. Crisis (Q3-Q4 2024)"]) * 100
        comparacion = comparacion.round(2)

        print("\n📊 COMPARACIÓN CRISIS VS RECUPERACIÓN (Empleo / Desempleo):")
        print(comparacion)
        return comparacion
