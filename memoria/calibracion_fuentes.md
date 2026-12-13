# 📊 Calibración y Rendimiento por Fuente — MasterBet

> Archivo autogenerado y actualizado por `python scripts/masterbet_memory.py recalcular`. Permite al agente saber en qué módulo y nivel de confianza apoyarse más o endurecer el filtro.

- **Última actualización**: `2026-12-11 23:09`
- **Total picks evaluados con resultado**: `101`

## 1. Efectividad del Filtro MasterBet

| Métrica | Valor | Detalle |
| :--- | :---: | :--- |
| **Asertividad en `✅ VA` (Hit Rate)** | `76.2%` | `48 / 63` acertados |
| **Picks perdedores evitados (`❌ NO VA` que perdieron)** | `42.1%` | `16 / 38` salvadas exitosas |
| **Falsos Positivos (`✅ VA` que perdieron)** | `15` | Errores que exigen nueva regla de veto |
| **Falsos Negativos (`❌ NO VA` que ganaron)** | `22` | Alertas de exceso de prudencia |

## 2. Rendimiento Real de la Web por Módulo y Confianza

| Módulo de Origen | Confianza Web | Total | Acertados (Bruto Web) | % Bruto Web | Aprobados (`VA`) | % Acierto con Filtro `VA` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Cuotas 1.35-2.00** | `Alta` | 0 | 0 | — | 0 | — |
| **Cuotas 1.35-2.00** | `Moderada-Alta` | 47 | 35 | 74.5% | 32 | 84.4% |
| **Cuotas 1.35-2.00** | `Moderada` | 11 | 9 | 81.8% | 6 | 83.3% |
| **Líneas Principales** | `Alta` | 4 | 3 | 75.0% | 2 | 50.0% |
| **Líneas Principales** | `Moderada-Alta` | 12 | 9 | 75.0% | 9 | 77.8% |
| **Líneas Principales** | `Moderada` | 0 | 0 | — | 0 | — |
| **Líneas Principales** | `Baja` | 27 | 14 | 51.9% | 14 | 57.1% |
| **Ambos (Doble Señal)** | `Cualquiera` | 61 | 39 | 63.9% | 39 | 64.1% |
