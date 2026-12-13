# 🗂️ Bóveda de Memoria Local — MasterBet

Esta carpeta contiene la memoria persistente del agente **MasterBet**. Funciona 100% en archivos locales de texto/Markdown y JSON (legibles directamente por el agente sin conexión externa y compatibles con **Obsidian** si deseas abrir esta carpeta como Vault).

## Archivos Principales
- [[reglas_activas]] (`reglas_activas.md`): Reglas de veto, señales a favor y lecciones aprendidas que el agente lee antes de cada tanda de picks.
- [[calibracion_fuentes]] (`calibracion_fuentes.md`): Estadísticas reales de acierto desglosadas por módulo (`Cuotas 1.35-2.00` vs `Líneas Principales`) y nivel de confianza (`Alta`, `Moderada-Alta`, `Moderada`).
- [[bitacora_errores]] (`bitacora_errores.md`): Análisis post-mortem de cada fallo (`VA` perdido o `NO VA` ganado).
- `historial_picks.json`: Registro estructurado de todas las apuestas filtradas y sus resultados reales.
- `jornadas/`: Reportes en Markdown día por día (`YYYY-MM-DD.md`) con todos los veredictos emitidos.
