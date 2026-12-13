#!/usr/bin/env python3
"""Gestor de memoria local y autocalibración para MasterBet (soporta sesiones paralelas)."""

from __future__ import annotations

import argparse
import contextlib
import csv
import json
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Iterator

ROOT_DIR = Path(__file__).resolve().parent.parent
MEMORIA_DIR = ROOT_DIR / "memoria"
JORNADAS_DIR = MEMORIA_DIR / "jornadas"
HISTORIAL_PATH = MEMORIA_DIR / "historial_picks.json"
CALIBRACION_PATH = MEMORIA_DIR / "calibracion_fuentes.md"
LOCK_PATH = MEMORIA_DIR / ".historial.lock"


@contextlib.contextmanager
def file_lock(timeout_sec: float = 10.0) -> Iterator[None]:
    """Bloqueo atómico entre procesos para evitar colisiones entre dos sesiones simultáneas."""
    MEMORIA_DIR.mkdir(parents=True, exist_ok=True)
    deadline = time.monotonic() + timeout_sec
    fd: int | None = None
    while True:
        try:
            fd = os.open(str(LOCK_PATH), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, f"{os.getpid()} {datetime.now().isoformat()}".encode("utf-8"))
            break
        except FileExistsError:
            # Limpiar lock huérfano si tiene más de 30 segundos
            try:
                if time.time() - LOCK_PATH.stat().st_mtime > 30:
                    LOCK_PATH.unlink(missing_ok=True)
                    continue
            except OSError:
                pass
            if time.monotonic() >= deadline:
                raise TimeoutError("No se pudo adquirir el lock de memoria tras 10s.")
            time.sleep(0.1)
    try:
        yield
    finally:
        if fd is not None:
            try:
                os.close(fd)
            except OSError:
                pass
        try:
            LOCK_PATH.unlink(missing_ok=True)
        except OSError:
            pass


def load_historial() -> dict[str, Any]:
    if not HISTORIAL_PATH.exists():
        return {
            "version": "1.0",
            "descripcion": "Base de datos local de picks evaluados por MasterBet",
            "picks": [],
        }
    return json.loads(HISTORIAL_PATH.read_text(encoding="utf-8"))


def save_historial(data: dict[str, Any]) -> None:
    MEMORIA_DIR.mkdir(parents=True, exist_ok=True)
    tmp_path = HISTORIAL_PATH.with_suffix(".json.tmp")
    tmp_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    os.replace(tmp_path, HISTORIAL_PATH)


def normalize_modulo(raw: str) -> str:
    val = (raw or "").strip().lower()
    if val in {
        "rango_135_200",
        "1.35-2.00",
        "1.35_2.00",
        "cuotas",
        "cuotas_bajas",
        "cuotas bajas",
        "panel1",
        "web1",
    }:
        return "rango_135_200"
    if val in {"lineas_principales", "líneas principales", "lineas principales", "principales", "panel2", "web2"}:
        return "lineas_principales"
    if val in {"ambos", "doble", "doble_senal"}:
        return "ambos"
    return "desconocido"


def normalize_confianza(raw: str) -> str:
    val = (raw or "").strip().lower().replace("_", "-")
    if val in {"alta", "high"}:
        return "Alta"
    if val in {"moderada-alta", "moderada alta", "media-alta"}:
        return "Moderada-Alta"
    if val in {"moderada", "media", "moderate"}:
        return "Moderada"
    if val in {"baja", "low"}:
        return "Baja"
    return "Desconocida"


def normalize_veredicto(raw: str) -> str:
    val = (raw or "").strip().upper().replace("✅", "").replace("❌", "").strip()
    if val in {"VA", "SI", "SÍ", "APROBADO"}:
        return "VA"
    if val in {"NO VA", "NO_VA", "NO", "DESCARTADO"}:
        return "NO VA"
    return "ESPERAR_ONCE"


def normalize_match_key(partido: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", " ", (partido or "").lower()).strip()
    tokens = [t for t in cleaned.split() if t not in {"vs", "v", "contra", "fc", "cf", "cd", "club"}]
    return " ".join(tokens)


def next_seq_for_date(picks: list[dict[str, Any]], date_compact: str) -> int:
    prefix = f"MB-{date_compact}-"
    max_seq = 0
    for p in picks:
        pid = p.get("id", "")
        if pid.startswith(prefix):
            tail = pid[len(prefix) :]
            if tail.isdigit():
                max_seq = max(max_seq, int(tail))
    return max_seq + 1


def render_jornada_md(fecha: str, picks: list[dict[str, Any]]) -> None:
    JORNADAS_DIR.mkdir(parents=True, exist_ok=True)
    day_picks = [p for p in picks if p.get("fecha_partido") == fecha]
    if not day_picks:
        return

    va_count = sum(1 for p in day_picks if p.get("veredicto") == "VA")
    no_va_count = sum(1 for p in day_picks if p.get("veredicto") == "NO VA")

    lines = [
        f"# 📅 Jornada {fecha} — MasterBet",
        "",
        f"- **Total evaluados (ambas sesiones)**: `{len(day_picks)}` | **✅ VA**: `{va_count}` | **❌ NO VA**: `{no_va_count}`",
        "",
        "| ID | Partido | Pick (Cuota) | Módulo / Confianza | Doble Señal | Veredicto | Estado Real | Razones Clave |",
        "| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- |",
    ]
    for p in day_picks:
        icon = "✅ VA" if p["veredicto"] == "VA" else ("❌ NO VA" if p["veredicto"] == "NO VA" else "⏳ ESPERAR")
        razones_str = " • ".join(p.get("razones", []))
        cuota_str = f"{p.get('cuota')}" if p.get("cuota") is not None else "—"
        mod_label = {
            "rango_135_200": "Cuotas 1.35-2.00",
            "lineas_principales": "Líneas Princ.",
            "ambos": "Ambos",
        }.get(p.get("modulo", ""), p.get("modulo", "—"))
        doble_str = "🔥 Sí" if p.get("doble_senal") else "—"
        estado = p.get("estado_pick", "PENDIENTE")
        if p.get("marcador_real"):
            estado = f"{estado} ({p['marcador_real']})"
        lines.append(
            f"| `{p['id']}` | {p.get('partido', '')} | {p.get('pick', '')} (`{cuota_str}`) | "
            f"{mod_label} · *{p.get('confianza_web', '—')}* | {doble_str} | **{icon}** | `{estado}` | {razones_str} |"
        )

    tmp_md = JORNADAS_DIR / f"{fecha}.md.tmp"
    target_md = JORNADAS_DIR / f"{fecha}.md"
    tmp_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.replace(tmp_md, target_md)


def cmd_registrar(args: argparse.Namespace) -> None:
    batch_path = Path(args.file)
    items = json.loads(batch_path.read_text(encoding="utf-8"))
    if isinstance(items, dict):
        items = [items]

    with file_lock():
        data = load_historial()
        picks: list[dict[str, Any]] = data["picks"]
        now_iso = datetime.now().isoformat(timespec="seconds")
        touched_dates: set[str] = set()
        created_ids: list[str] = []
        cruces_detectados: list[dict[str, str]] = []

        for item in items:
            fecha = item.get("fecha_partido") or datetime.now().strftime("%Y-%m-%d")
            date_compact = fecha.replace("-", "")
            seq = next_seq_for_date(picks, date_compact)
            pick_id = f"MB-{date_compact}-{seq:03d}"
            modulo_norm = normalize_modulo(item.get("modulo", ""))
            match_key = normalize_match_key(item["partido"])

            # Detectar cruce automático con la otra sesión en la misma fecha
            doble = bool(item.get("doble_senal", False)) or modulo_norm == "ambos"
            for prev in picks:
                if (
                    prev.get("fecha_partido") == fecha
                    and normalize_match_key(prev.get("partido", "")) == match_key
                    and prev.get("modulo") not in {modulo_norm, "desconocido"}
                ):
                    doble = True
                    prev["doble_senal"] = True
                    cruces_detectados.append(
                        {
                            "nuevo_id": pick_id,
                            "previo_id": prev["id"],
                            "partido": item["partido"],
                            "pick_previo": prev.get("pick", ""),
                            "veredicto_previo": prev.get("veredicto", ""),
                        }
                    )

            record = {
                "id": pick_id,
                "creado_en": now_iso,
                "fecha_partido": fecha,
                "deporte": item.get("deporte", "Fútbol"),
                "liga": item.get("liga", ""),
                "partido": item["partido"],
                "pick": item["pick"],
                "cuota": float(item["cuota"]) if item.get("cuota") not in (None, "") else None,
                "modulo": modulo_norm,
                "confianza_web": normalize_confianza(item.get("confianza_web", "")),
                "doble_senal": doble,
                "veredicto": normalize_veredicto(item.get("veredicto", "NO VA")),
                "razones": item.get("razones", []),
                "estado_pick": "PENDIENTE",
                "marcador_real": None,
                "notas_resultado": None,
            }
            picks.append(record)
            touched_dates.add(fecha)
            created_ids.append(pick_id)

        save_historial(data)
        for d in touched_dates:
            render_jornada_md(d, picks)

    print(
        json.dumps(
            {
                "registrados": len(created_ids),
                "ids": created_ids,
                "cruces_otra_sesion": cruces_detectados,
            },
            ensure_ascii=False,
        )
    )


def cmd_pendientes(args: argparse.Namespace) -> None:
    data = load_historial()
    pendientes = [p for p in data["picks"] if p.get("estado_pick") == "PENDIENTE"]
    if getattr(args, "fecha", None):
        pendientes = [p for p in pendientes if p.get("fecha_partido") == args.fecha]
    print(json.dumps({"total_pendientes": len(pendientes), "picks": pendientes}, indent=2, ensure_ascii=False))


def cmd_resolver(args: argparse.Namespace) -> None:
    updates = json.loads(Path(args.file).read_text(encoding="utf-8"))
    if isinstance(updates, dict):
        updates = [updates]
    by_id = {u["id"]: u for u in updates}

    with file_lock():
        data = load_historial()
        touched_dates: set[str] = set()
        updated_count = 0

        for p in data["picks"]:
            if p["id"] in by_id:
                u = by_id[p["id"]]
                estado = u["estado_pick"].strip().upper()
                if estado not in {"GANO", "PERDIO", "NULO"}:
                    raise ValueError(f"Estado inválido para {p['id']}: {estado}")
                p["estado_pick"] = estado
                p["marcador_real"] = u.get("marcador_real")
                p["notas_resultado"] = u.get("notas_resultado")
                p["auditado_en"] = datetime.now().isoformat(timespec="seconds")
                touched_dates.add(p["fecha_partido"])
                updated_count += 1

        save_historial(data)
        for d in touched_dates:
            render_jornada_md(d, data["picks"])
        recalcular_calibracion(data["picks"])

    print(json.dumps({"resueltos": updated_count}, ensure_ascii=False))


def pct(num: int, den: int) -> str:
    return f"{(num / den) * 100:.1f}%" if den > 0 else "—"


def recalcular_calibracion(picks: list[dict[str, Any]]) -> None:
    resueltos = [p for p in picks if p.get("estado_pick") in {"GANO", "PERDIO"}]

    va_res = [p for p in resueltos if p.get("veredicto") == "VA"]
    va_win = [p for p in va_res if p.get("estado_pick") == "GANO"]
    va_loss = [p for p in va_res if p.get("estado_pick") == "PERDIO"]

    nova_res = [p for p in resueltos if p.get("veredicto") == "NO VA"]
    nova_saved = [p for p in nova_res if p.get("estado_pick") == "PERDIO"]
    nova_missed = [p for p in nova_res if p.get("estado_pick") == "GANO"]

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    rows_spec = [
        ("Cuotas 1.35-2.00", "rango_135_200", "Alta"),
        ("Cuotas 1.35-2.00", "rango_135_200", "Moderada-Alta"),
        ("Cuotas 1.35-2.00", "rango_135_200", "Moderada"),
        ("Líneas Principales", "lineas_principales", "Alta"),
        ("Líneas Principales", "lineas_principales", "Moderada-Alta"),
        ("Líneas Principales", "lineas_principales", "Moderada"),
        ("Líneas Principales", "lineas_principales", "Baja"),
    ]

    table_lines = []
    for label, mod_key, conf_key in rows_spec:
        sub = [p for p in resueltos if p.get("modulo") == mod_key and p.get("confianza_web") == conf_key]
        sub_win = sum(1 for p in sub if p.get("estado_pick") == "GANO")
        sub_va = [p for p in sub if p.get("veredicto") == "VA"]
        sub_va_win = sum(1 for p in sub_va if p.get("estado_pick") == "GANO")
        table_lines.append(
            f"| **{label}** | `{conf_key}` | {len(sub)} | {sub_win} | {pct(sub_win, len(sub))} | "
            f"{len(sub_va)} | {pct(sub_va_win, len(sub_va))} |"
        )

    dobles = [p for p in resueltos if p.get("doble_senal") or p.get("modulo") == "ambos"]
    dobles_win = sum(1 for p in dobles if p.get("estado_pick") == "GANO")
    dobles_va = [p for p in dobles if p.get("veredicto") == "VA"]
    dobles_va_win = sum(1 for p in dobles_va if p.get("estado_pick") == "GANO")
    table_lines.append(
        f"| **Ambos (Doble Señal)** | `Cualquiera` | {len(dobles)} | {dobles_win} | {pct(dobles_win, len(dobles))} | "
        f"{len(dobles_va)} | {pct(dobles_va_win, len(dobles_va))} |"
    )

    md = "\n".join(
        [
            "# 📊 Calibración y Rendimiento por Fuente — MasterBet",
            "",
            "> Archivo autogenerado y actualizado por `python scripts/masterbet_memory.py recalcular`. Permite al agente saber en qué módulo y nivel de confianza apoyarse más o endurecer el filtro.",
            "",
            f"- **Última actualización**: `{now_str}`",
            f"- **Total picks evaluados con resultado**: `{len(resueltos)}`",
            "",
            "## 1. Efectividad del Filtro MasterBet",
            "",
            "| Métrica | Valor | Detalle |",
            "| :--- | :---: | :--- |",
            f"| **Asertividad en `✅ VA` (Hit Rate)** | `{pct(len(va_win), len(va_res))}` | `{len(va_win)} / {len(va_res)}` acertados |",
            f"| **Picks perdedores evitados (`❌ NO VA` que perdieron)** | `{pct(len(nova_saved), len(nova_res))}` | `{len(nova_saved)} / {len(nova_res)}` salvadas exitosas |",
            f"| **Falsos Positivos (`✅ VA` que perdieron)** | `{len(va_loss)}` | Errores que exigen nueva regla de veto |",
            f"| **Falsos Negativos (`❌ NO VA` que ganaron)** | `{len(nova_missed)}` | Alertas de exceso de prudencia |",
            "",
            "## 2. Rendimiento Real de la Web por Módulo y Confianza",
            "",
            "| Módulo de Origen | Confianza Web | Total | Acertados (Bruto Web) | % Bruto Web | Aprobados (`VA`) | % Acierto con Filtro `VA` |",
            "| :--- | :--- | :---: | :---: | :---: | :---: | :---: |",
            *table_lines,
            "",
        ]
    )
    tmp_cal = CALIBRACION_PATH.with_suffix(".md.tmp")
    tmp_cal.write_text(md, encoding="utf-8")
    os.replace(tmp_cal, CALIBRACION_PATH)


def cmd_recalcular(_args: argparse.Namespace) -> None:
    with file_lock():
        data = load_historial()
        recalcular_calibracion(data["picks"])
    print(json.dumps({"ok": True, "total_historial": len(data["picks"])}, ensure_ascii=False))


def cmd_importar_csv(args: argparse.Namespace) -> None:
    csv_path = Path(args.csv_file)
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    print(json.dumps(rows, indent=2, ensure_ascii=False))


def main() -> int:
    parser = argparse.ArgumentParser(description="Gestor de memoria local de MasterBet")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_reg = sub.add_parser("registrar", help="Registra lote JSON de picks evaluados")
    p_reg.add_argument("--file", required=True, help="Ruta al archivo JSON con lista de picks")
    p_reg.set_defaults(func=cmd_registrar)

    p_pen = sub.add_parser("pendientes", help="Lista picks pendientes de auditar (o de hoy de la otra sesión)")
    p_pen.add_argument("--fecha", required=False, help="Filtrar por fecha YYYY-MM-DD")
    p_pen.set_defaults(func=cmd_pendientes)

    p_res = sub.add_parser("resolver", help="Resuelve resultados reales desde lote JSON")
    p_res.add_argument("--file", required=True, help="Ruta al archivo JSON de resoluciones")
    p_res.set_defaults(func=cmd_resolver)

    p_rec = sub.add_parser("recalcular", help="Recalcula tabla de calibración en Markdown")
    p_rec.set_defaults(func=cmd_recalcular)

    p_csv = sub.add_parser("importar-csv", help="Lee un CSV de picks y lo imprime como JSON")
    p_csv.add_argument("csv_file", help="Ruta al CSV")
    p_csv.set_defaults(func=cmd_importar_csv)

    args = parser.parse_args()
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
