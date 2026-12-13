---
name: filtrar-picks
description: >-
  Ejecuta el segundo filtro de investigación profunda (VA / NO VA) sobre picks deportivos provenientes
  de los dos módulos web del usuario (Cuotas 1.35-2.00 y Líneas Principales) entregados por imagen,
  texto copiado o CSV, consultando la memoria de errores previos y registrando los veredictos.
---

# Skill: Filtrar Picks Deportivos (`VA` / `NO VA`)

Usa este procedimiento cada vez que el usuario envíe picks para evaluar.

## Paso 1: Cargar Memoria Previa y Revisar la Otra Sesión
1. Lee [reglas_activas.md](../../../memoria/reglas_activas.md) y [calibracion_fuentes.md](../../../memoria/calibracion_fuentes.md).
2. Ejecuta `python scripts/masterbet_memory.py pendientes` para ver:
   - Si la **otra sesión paralela** (`Cuotas 1.35-2.00` o `Líneas Principales`) ya registró hoy algún partido que también viene en tu lote actual.
   - Si hay picks pendientes de días anteriores sin auditar.
3. Ten presentes las reglas aprendidas (`[L-XX]`) que apliquen al deporte, liga o mercado de los picks recibidos.

## Paso 2: Extraer y Cruzar Entradas (Imagen, Texto o CSV)
1. **Extracción flexible**:
   - **Imagen / Captura**: Usa `read_file` sobre las imágenes adjuntas o rutas indicadas y extrae cada fila: *Deporte/Liga, Partido, Fecha/Hora, Mercado/Pick, Cuota, Módulo (`1.35-2.00` o `Líneas Principales`) y Nivel de Confianza (`Alta`, `Moderada-Alta`, `Moderada`)*.
   - **Texto pegado**: Parsea el texto directamente sin pedirle al usuario que lo reformatee.
   - **Archivo CSV**: Lee el CSV directamente o usa `python scripts/masterbet_memory.py importar-csv <ruta>`.
2. **Cruce de los dos módulos**:
   - Identifica si un mismo partido aparece en **ambos módulos** (`Cuotas 1.35-2.00` y `Líneas Principales`):
     - Si apuntan en la misma dirección -> márcalo como **`ambos` (Doble Señal)**.
     - Si apuntan en direcciones opuestas o contradictorias -> activa alerta de contradicción (`[R-05]`).

## Paso 3: Investigación Web Profunda en Tiempo Real (`search_web`)
**PROHIBIDO** hacer regresiones o re-calcular probabilidades estadísticas abstractas. Por cada partido, investiga hechos reales y actuales con `search_web`:
1. **Bajas, lesiones, suspensiones y alineación probable**: ¿Falta un jugador clave (goleador, creador, portero/defensa central, pívot/base titular) cuya ausencia sea reciente?
2. **Últimos 5 partidos reales y contexto competitivo**: ¿Cómo vienen jugando realmente (más allá del promedio anual)? ¿Vienen en caída libre o racha engañosa?
3. **Calendario y fatiga**: ¿Jugaron prórroga/copa hace 48-72 h o tienen partido decisivo en 3 días que invite a rotar titulares?
4. **Motivación en tabla / torneo**: ¿Qué se juega cada equipo hoy (título, clasificación, descenso, partido intrascendente)?
5. **Clima / Cancha / Localía** (cuando aplique al deporte y mercado, especialmente en *Overs/Unders* al aire libre o altura).

## Paso 4: Criterio de Veredicto (`✅ VA` vs `❌ NO VA`)
Aplica las reglas de `memoria/reglas_activas.md`:
- **`✅ VA`**: No existen banderas rojas críticas en la búsqueda en vivo y el contexto real respalda (o no contradice en confianza `Alta`) el pronóstico de la red neuronal.
- **`❌ NO VA`**: Existe al menos una razón fáctica concreta de peligro (baja clave, rotación probable, clima adverso al mercado, desmotivación real, contradicción entre módulos, o confianza `Moderada` sin ventaja clara).
- **`⏳ ESPERAR ONCE`** *(Excepcional)*: Solo cuando toda la tesis depende de 1 jugador estrella catalogado como *Game-Time Decision / En duda* minutos antes del juego; indica explícitamente: *"Si juega titular -> VA; si es suplente/baja -> NO VA"*.

## Paso 5: Guardar en Memoria Local
Registra todos los picks evaluados en `memoria/historial_picks.json` y genera el resumen de la jornada en `memoria/jornadas/YYYY-MM-DD.md` pasando un JSON temporal a:
```powershell
python scripts/masterbet_memory.py registrar --file <ruta_json_lote>
```
Esquema esperado para `--file` (lista JSON de objetos):
```json
[
  {
    "fecha_partido": "2026-12-10",
    "deporte": "Fútbol",
    "liga": "Champions League",
    "partido": "Equipo A vs Equipo B",
    "pick": "Más de 2.5 goles",
    "cuota": 1.72,
    "modulo": "rango_135_200",
    "confianza_web": "Alta",
    "doble_senal": false,
    "veredicto": "VA",
    "razones": [
      "Ambos con delanteras titulares completas confirmadas.",
      "4 de los últimos 5 de cada uno superaron 2.5 goles y ambos necesitan ganar para clasificar.",
      "Clima despejado sin viento en estadio."
    ]
  }
]
```
*(Valores válidos para `modulo`: `rango_135_200`, `lineas_principales`, `ambos`, `desconocido`. Valores válidos para `confianza_web`: `Alta`, `Moderada-Alta`, `Moderada`, `Baja`, `Desconocida`. En `lineas_principales` se analizan `Alta`, `Moderada-Alta` y `Baja` —descartando solo `Sin nivel < 1.50`—. Valores válidos para `veredicto`: `VA`, `NO VA`, `ESPERAR_ONCE`).*

## Paso 6: Entregar Veredicto Directo al Usuario
Responde con:
1. Tabla limpia con **Partido**, **Pick (Cuota)**, **Origen / Confianza**, **Veredicto (`✅ VA` / `❌ NO VA`)** y **Razón concreta verificada**.
2. Lista corta de **Recomendación final** (los `✅ VA` ordenados por solidez).
