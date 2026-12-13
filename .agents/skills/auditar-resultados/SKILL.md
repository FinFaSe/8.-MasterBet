---
name: auditar-resultados
description: >-
  Audita los resultados reales de los partidos filtrados anteriormente, detecta errores del agente
  (Falsos Positivos donde dijo VA y perdió, o Falsos Negativos donde dijo NO VA y ganó), actualiza
  las estadísticas de calibración y escribe nuevas reglas aprendidas en la memoria persistente.
---

# Skill: Auditar Resultados y Automejorar (`Post-Mortem`)

Usa este procedimiento cuando el usuario pida revisar cómo salieron las apuestas, comparta resultados o pida que el agente aprenda de la jornada anterior.

## Paso 1: Consultar Picks Pendientes
Ejecuta:
```powershell
python scripts/masterbet_memory.py pendientes
```
Obtendrás los picks con estado `PENDIENTE` (y sus `id`).

## Paso 2: Verificar Resultados Reales (`search_web`)
Para cada partido pendiente (a menos que el usuario ya haya entregado el marcador exacto):
1. Busca en `search_web` el marcador final oficial y las estadísticas necesarias para liquidar el mercado exacto (goles, córners, puntos, tarjetas, hándicap, etc.).
2. Si hubo un error (`VA` que perdió o `NO VA` que ganó), investiga brevemente **qué ocurrió en el partido** (expulsión temprana, rotación sorpresa que no vimos, jugador lesionado en calentamiento, planteamiento ultradefensivo, etc.).

## Paso 3: Liquidar Picks y Recalcular Métricas
Actualiza los resultados pasando un archivo JSON de resoluciones o resolviendo por ID:
```powershell
python scripts/masterbet_memory.py resolver --file <ruta_json_resoluciones>
python scripts/masterbet_memory.py recalcular
```
Esquema para `--file` en `resolver`:
```json
[
  {
    "id": "MB-20261210-001",
    "estado_pick": "GANO",
    "marcador_real": "2-1",
    "notas_resultado": "Se cumplió el Over 2.5 al minuto 74."
  }
]
```
*(Valores válidos para `estado_pick`: `GANO`, `PERDIO`, `NULO`).*

## Paso 4: Post-Mortem y Actualización de Criterio (Automejora)
Clasifica cada pick liquidado:
- **`VA` + `GANO`** -> ✅ Acierto confirmado.
- **`NO VA` + `PERDIO`** -> 🛡️ Salvada exitosa (el filtro evitó perder dinero).
- **`VA` + `PERDIO` (FALSO POSITIVO — Prioridad Máxima)**:
  1. Documenta el caso en [bitacora_errores.md](../../../memoria/bitacora_errores.md).
  2. Añade o refina una regla `[L-XX]` en [reglas_activas.md](../../../memoria/reglas_activas.md) indicando qué señal concreta buscar o vetar la próxima vez.
- **`NO VA` + `GANO` (FALSO NEGATIVO — Revisión de Sobre-filtrado)**:
  1. Evalúa si fue buena decisión que salió por fortuna (ej. gol al 90+7' con dos expulsados) o si **fuiste demasiado temeroso** ante un dato irrelevante en un pick de confianza `Alta`.
  2. Si hubo exceso de prudencia, regístralo en [bitacora_errores.md](../../../memoria/bitacora_errores.md) y ajusta [reglas_activas.md](../../../memoria/reglas_activas.md) para no vetar picks sólidos por razones débiles.

## Paso 5: Reporte Claro al Usuario
Muestra al usuario:
1. Balance de la jornada auditada (`VA` acertados/fallados y cuántas derrotas evitó el filtro con `NO VA`).
2. Qué aprendió hoy el agente (las nuevas reglas `[L-XX]` guardadas en su memoria para la siguiente tanda).
