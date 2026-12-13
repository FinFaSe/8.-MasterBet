# 🔍 Bitácora de Errores y Post-Mortem — MasterBet

> Cada vez que un `✅ VA` falla (**Falso Positivo**) o un `❌ NO VA` se cumple con claridad (**Falso Negativo**), el agente documenta aquí la causa raíz real del partido y qué regla nueva creó o ajustó en `[[reglas_activas]]`.

---

## Plantilla de Registro Post-Mortem

```markdown
### [YYYY-MM-DD] Partido — Pick (Cuota) | Tipo: FALSO POSITIVO / FALSO NEGATIVO
- **Origen / Confianza**: Cuotas 1.35-2.00 | Líneas Principales — Alta / Moderada-Alta / Moderada
- **Decisión dada**: VA / NO VA — *Razón original dada*
- **Resultado real**: Marcador y desarrollo clave del partido
- **Diagnóstico del error**: ¿Qué señal pasamos por alto o sobrevaloramos?
- **Ajuste aplicado**: Referencia a la regla creada/modificada en `reglas_activas.md` (ej. `[L-01]`)
```

---

## Historial de Post-Mortems

### [2026-12-10] Jornada Cuotas 1.35-2.00 — Balance: VA 18/21 (85.7%) · NO VA salvadas 8/13 · Top 7/8

**Falsos Positivos (3)**
- **76ers vs Pistons — LeBron +14.5 pts (1.37)**: 12 pts, DET ganó 110-93. Asumimos que la baja de Jaylen Brown subiría su volumen, pero el rival "diezmado" dominó y LeBron (41 años) no tuvo uso extra. → `[L-01]`
- **Suns vs Thunder — Suns +9.5 (1.35)**: OKC ganó por 19 pese a 5 bajas. Sobrevaloramos las bajas de un equipo de élite con sistema profundo. → `[L-01]`
- **Merrimack vs Vermont — Merrimack +2.5 (1.35)**: perdió 74-84. Aprobamos solo por localía/proyección, sin dato contextual real. → `[L-03]`

**Falsos Negativos (5)**
- Pistons +5.5 1C (DET 31-24), Wolves gana 1T (52-50), Jazz +6.5 1C (35-39), Bassey +7.5 (14 pts), Plzen +2.5 (ganó 3-2).
- **Diagnóstico**: 3 de los 5 fueron vetos por "equipo diezmado" que luego compitió o ganó. Bassey se vetó por una suposición táctica (quinteto small-ball) sin prueba de minutos reducidos. → `[L-01]`, `[L-02]`

**Salvadas destacadas**: Powell (14 pts al volver de lesión), Giannis Questionable (21 pts), Canucks sin delanteros (1 gol), Sunderland con 7 bajas (0-3), Wisconsin empate en 60 min.

---

## Jornada 2026-12-10 (`Líneas Principales`)

### 🔴 Falsos Positivos (`VA` que perdieron)
1. **Bournemouth vs Plzen — `Menos de 3.5 goles` (`2-3`, 5 goles)**: Se asumió que la rotación masiva de Bournemouth favorecía el Under, pero rotar también a la zaga/portero frente a un Plzen que venía de golear 4-0 a Benfica abrió el partido.
2. **Bayer Leverkusen vs Beşiktaş — `Beşiktaş +1.5` (`4-0`)**: Leverkusen impuso jerarquía local pese a tener suplentes ofensivos en banca.
3. **Bloque `Baja` (4 fallos: `Gana Mogi` 84-96, `Gana Merrimack` 74-84, `Curry -4.5 ast` 6 ast, `Simons -1.5 reb` 3 reb)**: El nivel `Baja` en cuotas `>= 1.50` tuvo alta varianza (`3/7` = `42.9%`).

### 🟡 Falsos Negativos (`NO VA` que ganaron)
- **Fútbol `Alta` (`Borac +1.5` 1-0, `Egnatia +4.5 tarjetas` 5A+1R)**: En confianza `Alta`, vetar por promedio arbitral de `4.0` (muy cerca de `4.5`) o por bajas en un hándicap largo (`+1.5`) fue exceso de prudencia.
- **AC Milan -0.5 (`3-0`)**: Aunque Milan rotó, Sunderland llegó con 7 bajas y no compitió.

---

## Jornada 2026-12-11 (`Líneas Principales`)

### 🔴 Falsos Positivos (`VA` que perdieron)
1. **Udinese vs Frosinone — `Frosinone -0.5 córners` (6-6)**: Hándicap de córners -0.5 es frágil: un empate lo pierde pese a promedio 7.2 vs 4.7. Frosinone anotó rápido y jugó cerrado.
2. **Genk vs Leuven — `Genk -0.5` (0-2)** y **Colorado State vs Wyoming — `Gana Wyoming` (2OT)**: nivel `Baja`; el favorito local/visitante de bajo consenso (~51-56%) falló.

### 🟡 Falsos Negativos (`NO VA` que ganaron)
- **Columbia vs Army `+10.5`** (88-82), **Al Kholood vs Al Hilal BTTS** (2-2), **Elche +0.5** (0-0): vetos por contexto de favorito que no se tradujeron en resultado; hándicaps amplios o +0.5 en `Baja` contra equipo en crisis siguen cubriendo con frecuencia.

### 🛡️ Salvadas
- Celtics-Spurs Over 213.5 (178 pts), Udinese +0.5 (2-3), Wemby PRA over 45.5 (45), por jugadores en duda y defensas élite.

### [2026-12-11] Jornada Cuotas 1.35-2.00 — Balance: VA 14/17 (82.4%) · NO VA salvadas 0/7 · Top 6/8 (75.0%)
- **Falsos Positivos (3)**: Hamburgo o empate (1-3 Schalke), Elche-Sevilla +0.5 1T (0-0), Celtics +4.5 1Q (22-32, aunque Celtics ganó el juego 94-84).
- **Falsos Negativos (7)**: PAO-Olympiacos +155.5 (159 pts), Leuven +1.5 (0-2), Albacete +1.5 (3-3), Auxerre +2.5 tiros al arco (3), Fox -1.5 triples (0), Harper -4.5 ast (3), Arbroath BTTS/+2.5 (1-4).
- **Diagnóstico**: En `Moderada-Alta` seguimos arriba del 82% en `VA`, pero fuimos demasiado estrictos en `NO VA` vetando mercados de goles/puntos por bajas puntuales o clima.
