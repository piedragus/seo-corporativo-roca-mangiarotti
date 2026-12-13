#!/usr/bin/env python3
"""Genera descargas/planilla-de-doblado-modelo.xlsx y .csv (correr después de generar.py).
Uso: <venv con openpyxl>/python _build/planilla.py"""
import json, csv, pathlib
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
RAIZ = pathlib.Path(__file__).resolve().parent.parent
ej = json.loads((RAIZ / "_build/planilla-ejemplo.json").read_text(encoding="utf-8"))
KG = {6: 0.222, 8: 0.395, 10: 0.617, 12: 0.888, 16: 1.578}
COLS = ["Posición", "Elemento", "Forma y medidas (cm)", "Ø (mm)", "Largo de corte (cm)", "Cant. por elemento",
        "Elementos iguales", "Cant. total", "kg (aprox.)", "Observaciones"]
wb = Workbook(); ws = wb.active; ws.title = "Planilla de doblado"
ws["A1"] = "PLANILLA DE DOBLADO — modelo · Armaduras Roca · armadurasroca.com.ar"
ws["A1"].font = Font(bold=True, size=14)
ws["A2"] = "Obra: ________________   Fecha: ________   Contacto: ________________"
ws["A3"] = "Medidas de estribos: EXTERIORES del estribo (no de la columna). Si no sabés el largo de corte, dejalo vacío: lo calculamos nosotros."
ws["A3"].font = Font(italic=True, size=9)
ws.append([]); ws.append(COLS)
cab = 5
negro = PatternFill("solid", fgColor="0D141B"); borde = Border(*(Side(style="thin", color="BBBBBB"),) * 4)
for c in ws[cab]: c.font = Font(bold=True, color="FFFFFF"); c.fill = negro; c.alignment = Alignment(wrap_text=True, vertical="center")
for i, (pos, elem, forma, d, L, porE, nE) in enumerate(ej, start=cab + 1):
    ws.append([pos, elem, forma, d, L, porE, nE, None, None, "" if L else "Largo de corte: lo calcula el taller"])
    ws[f"H{i}"] = f"=F{i}*G{i}"
    ws[f"I{i}"] = f'=IF(E{i}="","",ROUND(E{i}/100*H{i}*VLOOKUP(D{i},$L$6:$M$10,2,FALSE),1))'
for j in range(cab + len(ej) + 1, cab + len(ej) + 16):  # filas vacías para completar
    ws[f"H{j}"] = f'=IF(F{j}="","",F{j}*G{j})'
    ws[f"I{j}"] = f'=IF(OR(E{j}="",H{j}=""),"",ROUND(E{j}/100*H{j}*VLOOKUP(D{j},$L$6:$M$10,2,FALSE),1))'
ws["L5"], ws["M5"] = "Ø (mm)", "kg/m"
for c in (ws["L5"], ws["M5"]): c.font = Font(bold=True, color="FFFFFF"); c.fill = negro
for k, (d, kg) in enumerate(KG.items(), start=6): ws[f"L{k}"], ws[f"M{k}"] = d, kg
for row in ws.iter_rows(min_row=cab, max_row=cab + len(ej) + 15, max_col=10):
    for c in row: c.border = borde
for col, w in zip("ABCDEFGHIJ", [10, 20, 34, 8, 12, 12, 12, 11, 11, 34]): ws.column_dimensions[col].width = w
ws.freeze_panes = "A6"
wb.save(RAIZ / "descargas/planilla-de-doblado-modelo.xlsx")
with open(RAIZ / "descargas/planilla-de-doblado-modelo.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh, delimiter=";")
    w.writerow(COLS)
    for pos, elem, forma, d, L, porE, nE in ej:
        tot = porE * nE
        kg = f"{L/100*tot*KG[d]:.1f}".replace(".", ",") if L else ""
        w.writerow([pos, elem, forma, d, L or "", porE, nE, tot, kg, "" if L else "Largo de corte: lo calcula el taller"])
print("ok")
