# 🧠 Reglas Activas y Lecciones Aprendidas — MasterBet

> Este archivo es la **memoria viva de criterio** del agente. Se lee obligatoriamente antes de evaluar cualquier jornada y se actualiza tras cada auditoría post-partido.

---

## 1. Reglas Base de Investigación (Semilla Inicial)

### 🔴 Motivos de Veto Directo (`❌ NO VA`)
- **[R-01] Baja reciente de pieza estructural**: Si el goleador principal, arquero titular, mariscal/base estrella o eje defensivo es baja confirmada reciente (últimas 48 h) y la red neuronal probablemente calculó probabilidades con estadísticas de toda la temporada, descartar el pick a favor de ese equipo.
- **[R-02] Trampa de rotación / Partido sándwich**: Si un favorito juega torneo internacional o partido definitorio en los próximos 3–4 días y hay reportes de rotación o suplentes, vetar cuotas bajas (`1.35–1.55`) a ganador directo o hándicap.
- **[R-03] Falta de motivación real al cierre de torneo**: Equipo matemáticamente clasificado o sin nada en juego enfrentando a un rival que se juega descenso, clasificación o título -> vetar picks a favor del equipo sin urgencia, aunque tenga mejor estadística general.
- **[R-04] Clima extremo contra mercados de puntos/goles altos**: Lluvia torrencial, nieve, viento fuerte (>35 km/h) o cancha en mal estado reportado -> vetar *Overs* de goles/puntos o picks que dependan de juego ofensivo fluido.
- **[R-05] Contradicción entre módulos**: Si `Cuotas 1.35-2.00` y `Líneas Principales` sugieren escenarios opuestos o incoherentes para el mismo partido, vetar ambos salvo que la investigación de última hora aclare rotundamente uno.

### 🟢 Señales de Refuerzo (`✅ VA`)
- **[R-06] Doble confirmación + Once limpio**: Cuando un partido aparece alineado tanto en `Cuotas 1.35-2.00` como en `Líneas Principales` con confianza `Alta` o `Moderada-Alta`, sin bajas clave nuevas y con racha coherente en los últimos 5 partidos -> prioridad máxima (`Tier 1`).
- **[R-07] Exigencia según confianza de la red neuronal**:
  - **Confianza `Alta`**: Parte con presunción favorable; solo decir `NO VA` si aparece una bandera roja real verificada (baja, rotación, clima, desmotivación o racha reciente rota). No inventar excusas menores para descartarlo.
  - **Confianza `Moderada-Alta`**: Exige que el contexto actual (últimos 5 partidos + bajas + localía/motivación) respalde activamente el pick.
  - **Confianza `Moderada` / `Baja` (en `Líneas Principales`, cuotas `>= 1.50`)**: Sí se incorpora al análisis (solo se descarta `Sin nivel < 1.50` en Líneas Principales). Parte con máximo rigor y escepticismo: solo aprobar `✅ VA` en aquellos picks donde converja señal sólida del modelo (valor matemático o probabilidad destacada) **y** una ventaja contextual clara verificada en tiempo real (bajas graves del rival, racha contundente en últimos 5 juegos, rol/minutos garantizados). Ante contradicciones internas del mismo partido o dudas de rotación/lesión -> `❌ NO VA`.

---

## 2. Lecciones Aprendidas de Jornadas Reales

*(Aquí el agente añadirá automáticamente reglas numeradas `[L-01]`, `[L-02]`... extraídas de sus propios errores `Falso Positivo` y `Falso Negativo` en `bitacora_errores.md`.)*

- **[L-01] (2026-12-10) Las bajas múltiples NO son veto automático en NBA a nivel equipo**: Equipos con 3+ bajas (DET, OKC, MIN) compitieron o ganaron. El veto `[R-01]` aplica con fuerza a *props del jugador ausente o a mercados de goles/ataque del equipo (NHL, fútbol)*, pero para hándicaps/1C/1T NBA exige además una mala racha reciente con esas mismas bajas. Tampoco aprobar el prop de un compañero solo por "más uso" si es veterano (+35 años) y el rival es defensivo.
- **[L-02] (2026-12-10) No vetar props de suplentes por suposiciones tácticas**: Un quinteto *small-ball* no implica menos minutos del pívot suplente. Solo vetar con evidencia de minutos reducidos (DNP recientes, restricción oficial).
- **[L-03] (2026-12-10) Hándicaps NCAA de equipos pequeños**: No aprobar solo por localía o proyección del mercado; exigir dato contextual verificable (racha, bajas del rival). Sin dato -> `NO VA`.
- **[L-04] (2026-12-10) Lo que sí funcionó (mantener)**: Vetos por jugador `Questionable`, retornos de lesión larga (restricción de minutos) y ataques NHL sin sus centros top. Props de jugadores en racha 5/5 sobre la línea fueron 6/7.

- **[L-05] (2026-12-10, Líneas Principales) Rotación masiva del favorito ≠ Under automático**: Si un favorito ya clasificado rota también zaga y portero (Bournemouth 2-3 Plzeň), no asumir partido cerrado; verificar la pegada reciente del rival antes de aprobar `Under`.
- **[L-06] (2026-12-10) No sobre-vetar picks `Alta` por márgenes estrechos**: No descartar `Más de 4.5 tarjetas` si el árbitro promedia ~4.0 (Egnatia: 5A+1R), ni vetar hándicaps `+1.5` salvo crisis total (Borac +1.5 cubrió).
- **[L-07] (2026-12-10 y 11) Nivel `Baja` en `Líneas Principales`**: Rindió 3/7 el 10-dic y 5/7 el 11-dic. Aprobar solo con consenso de los 3 modelos >=58% o ventaja contextual verificable (bajas, racha, árbitro). Los favoritos de ~51-56% (Mogi, Merrimack, Genk, Wyoming) fallaron; evitar líneas cortas individuales tipo `-1.5` rebotes.
- **[L-08] (2026-12-11) Hándicap -0.5 de córners es frágil**: Un empate lo pierde (Frosinone 6-6 con promedio 7.2 vs 4.7). Preferir total de córners o un colchón mayor.
- **[L-09] (2026-12-11) No vetar de más hándicaps +0.5 o amplios en `Baja`/`Moderada-Alta`**: Army +10.5, Elche +0.5 y Al Kholood BTTS ganaron aun con rival en crisis o favorito fuerte. Vetar solo con bandera roja concreta, no por jerarquía del rival.
- **[L-10] (2026-12-11) Props de jugadores `Questionable` en finales: veto correcto**: Wembanyama PRA (45 vs línea 45.5) y Over del Celtics-Spurs (178 pts) confirmaron el veto. Mantener.
