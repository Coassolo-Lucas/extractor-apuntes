#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
Extractor y Jerarquizador de Apuntes para NotebookLM
================================================================================
Clasificación visual por 5 colores de resaltado:

  1. 📌 Título (#8E7CC3):
     Título dentro de la unidad o tema principal (## 📌 [TÍTULO] <texto>).
  2. 🏷️ Subtítulo (#FFE599):
     Subtítulo temático o división intermedia (### 🏷️ [SUBTÍTULO] <texto>).
  3. 🔴 Concepto Importante (#FF9900):
     Concepto clave y definición esencial (#### 🔴 [CONCEPTO IMPORTANTE] <texto>).
  4. 🟠 Información Relacionada (#F9CB9C):
     Explicaciones y conceptos vinculados (- 🟠 [Información Relacionada]: <texto>).
  5. 🟣 Información Adicional (#D9D2E9):
     Ejemplos, detalles y notas complementarias (  - 🟣 [Información Adicional]: <texto>).

Carpetas de trabajo:
  - input/  -> Coloca aquí los archivos PDF exportados de Google Docs.
  - output/ -> Aquí se generarán los archivos Markdown estructurados para NotebookLM.
================================================================================
"""

import os
import sys
import re
import math
import argparse

try:
    import pymupdf  # PyMuPDF
except ImportError:
    print("\n❌ Error: 'pymupdf' no está instalado.")
    print("👉 Instálalo con: pip install pymupdf\n")
    sys.exit(1)


# Directorios base del proyecto
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_DIR = os.path.join(BASE_DIR, "input")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# Configuración de los 5 colores de estudio (HEX -> Definición)
STUDY_COLORS = {
    "#8E7CC3": {
        "level": 1,
        "name": "Título",
        "tag": "📌 [TÍTULO]",
        "rgb": (142, 124, 195)
    },
    "#FFE599": {
        "level": 2,
        "name": "Subtítulo",
        "tag": "🏷️ [SUBTÍTULO]",
        "rgb": (255, 229, 153)
    },
    "#FF9900": {
        "level": 3,
        "name": "Concepto Importante",
        "tag": "🔴 [CONCEPTO IMPORTANTE]",
        "rgb": (255, 153, 0)
    },
    "#F9CB9C": {
        "level": 4,
        "name": "Información Relacionada",
        "tag": "🟠 [Información Relacionada]",
        "rgb": (249, 203, 156)
    },
    "#D9D2E9": {
        "level": 5,
        "name": "Información Adicional",
        "tag": "🟣 [Información Adicional]",
        "rgb": (217, 210, 233)
    }
}


def rgb_to_hex(rgb):
    """Convierte tupla/lista RGB (0.0 - 1.0) a formato HEX '#RRGGBB'."""
    r, g, b = [max(0, min(255, int(round(c * 255)))) for c in rgb[:3]]
    return f"#{r:02X}{g:02X}{b:02X}"


def color_distance(rgb1, rgb2):
    """Calcula la distancia euclidiana entre dos colores RGB (0-255)."""
    return math.sqrt(sum((c1 - c2) ** 2 for c1, c2 in zip(rgb1, rgb2)))


def classify_color(rgb, tolerance=18.0):
    """
    Clasifica un color RGB (0.0 - 1.0) comparándolo con los colores de estudio.
    Retorna la configuración del color si coincide (directo o por tolerancia), o None.
    """
    hex_str = rgb_to_hex(rgb).upper()

    # 1. Coincidencia exacta por HEX
    if hex_str in STUDY_COLORS:
        return STUDY_COLORS[hex_str]

    # 2. Coincidencia por proximidad RGB (para variaciones mínimas de redondeo en PDFs)
    current_rgb255 = tuple(int(round(c * 255)) for c in rgb[:3])
    best_match = None
    min_dist = float('inf')

    for target_hex, conf in STUDY_COLORS.items():
        dist = color_distance(current_rgb255, conf['rgb'])
        if dist < min_dist and dist <= tolerance:
            min_dist = dist
            best_match = conf

    return best_match


def get_page_markings(page):
    """
    Extrae anotaciones estándar de resaltado y rectángulos vectoriales de Google Docs.
    """
    highlights = []

    # 1. Anotaciones formales de PDF (Highlight)
    for a in page.annots():
        atype = a.type[1]
        if atype != 'Highlight':
            continue
        c = a.colors.get('stroke') or a.colors.get('fill') or [0, 0, 0]
        color = tuple(float(v) for v in c[:3])
        quads = []
        if a.vertices and len(a.vertices) >= 4:
            for i in range(0, len(a.vertices), 4):
                quads.append(pymupdf.Quad(a.vertices[i:i+4]).rect)
        else:
            quads.append(a.rect)

        for q in quads:
            highlights.append({'rect': q, 'color': color, 'source': 'annot'})

    # 2. Dibujos vectoriales directos de Google Docs (rectángulos con relleno de color)
    for d in page.get_drawings():
        rect = pymupdf.Rect(d['rect'])
        if rect.width > page.rect.width * 0.9 and rect.height > page.rect.height * 0.9:
            continue

        fill = d.get('fill')
        if fill is not None and fill != (1.0, 1.0, 1.0) and rect.height >= 4:
            highlights.append({
                'rect': rect,
                'color': tuple(float(v) for v in fill[:3]),
                'source': 'drawing'
            })

    return highlights


def calibrate_document(pdf_path, start_page=1, end_page=None):
    """Inspecciona y muestra en consola los colores detectados en el PDF."""
    if not os.path.exists(pdf_path):
        print(f"\n❌ Error: No se encontró el archivo '{pdf_path}'")
        return

    doc = pymupdf.open(pdf_path)
    total_pages = len(doc)
    start_idx = max(0, start_page - 1)
    end_idx = min(total_pages, end_page) if end_page else total_pages

    print("\n" + "=" * 78)
    print(f"🔍 CALIBRACIÓN DE COLORES: '{os.path.basename(pdf_path)}'")
    print(f"   Páginas analizadas: {start_idx + 1} a {end_idx} (Total: {total_pages})")
    print("=" * 78)

    stats = {}
    for pno in range(start_idx, end_idx):
        page = doc[pno]
        for h in get_page_markings(page):
            rgb = h['color']
            hex_c = rgb_to_hex(rgb)
            rgb255 = tuple(int(round(c * 255)) for c in rgb[:3])
            key = (hex_c, rgb255)
            stats[key] = stats.get(key, 0) + 1

    if not stats:
        print("\n⚠️ No se encontraron colores de resaltado en el rango seleccionado.\n")
        return

    print("\n{:<10} {:<18} {:<12} {:<32}".format(
        "HEX", "RGB (0-255)", "Ocurrencias", "Clasificación"
    ))
    print("-" * 75)

    for (hex_c, rgb255), count in sorted(stats.items(), key=lambda x: -x[1]):
        rgb_float = tuple(c / 255.0 for c in rgb255)
        matched_conf = classify_color(rgb_float)
        if matched_conf:
            desc = f"{matched_conf['tag']} ({matched_conf['name']})"
        else:
            desc = "❌ Descartado (otro color)"

        print("{:<10} {:<18} {:<12} {:<32}".format(hex_c, str(rgb255), count, desc))

    print("-" * 75)
    print("\n🎯 Colores objetivo configurados:")
    for target_hex, conf in STUDY_COLORS.items():
        print(f"   - {conf['tag']:<35} ({conf['name']}): {target_hex}")
    print()


def extract_study_notes(pdf_path, output_md, start_page=1, end_page=None):
    """Procesa el PDF y escribe el resumen jerarquizado en Markdown."""
    if not os.path.exists(pdf_path):
        print(f"\n❌ No se encontró el archivo: '{pdf_path}'")
        return False

    os.makedirs(os.path.dirname(os.path.abspath(output_md)), exist_ok=True)

    doc = pymupdf.open(pdf_path)
    total_pages = len(doc)
    start_idx = max(0, start_page - 1)
    end_idx = min(total_pages, end_page) if end_page else total_pages

    print("\n" + "=" * 70)
    print(f"🚀 Extrayendo apuntes de: {os.path.basename(pdf_path)}")
    print(f"📄 Rango: Páginas {start_idx + 1} a {end_idx} (de {total_pages})")
    print(f"🎯 Salida: {output_md}")
    print("=" * 70)

    raw_items = []

    for pno in range(start_idx, end_idx):
        page = doc[pno]
        highlights = get_page_markings(page)
        if not highlights:
            continue

        words = page.get_text("words")
        page_classified_words = []

        for w in words:
            # w: (x0, y0, x1, y1, word_text, block_no, line_no, word_no)
            w_rect = pymupdf.Rect(w[0], w[1], w[2], w[3])
            center = pymupdf.Point((w[0] + w[2]) / 2.0, (w[1] + w[3]) / 2.0)
            w_text = w[4].strip()
            if not w_text:
                continue

            matched_color = None
            for h in highlights:
                if h['rect'].contains(center) or (not (w_rect & h['rect']).is_empty and (w_rect & h['rect']).width > w_rect.width * 0.35):
                    matched_color = h['color']
                    break

            if not matched_color:
                continue

            conf = classify_color(matched_color)
            if not conf:
                continue

            page_classified_words.append({
                'text': w_text,
                'level': conf['level'],
                'page': pno + 1,
                'y': w[1],
                'x': w[0]
            })

        # Agrupar palabras contiguas que tengan el mismo nivel
        cur_group = None
        for pw in page_classified_words:
            if cur_group is None:
                cur_group = {'level': pw['level'], 'text': pw['text'], 'page': pw['page'], 'y0': pw['y'], 'x0': pw['x']}
            elif cur_group['level'] == pw['level']:
                cur_group['text'] += ' ' + pw['text']
            else:
                raw_items.append(cur_group)
                cur_group = {'level': pw['level'], 'text': pw['text'], 'page': pw['page'], 'y0': pw['y'], 'x0': pw['x']}
        if cur_group:
            raw_items.append(cur_group)

    if not raw_items:
        print("\n⚠️ No se encontraron fragmentos con los colores configurados.")
        return False

    raw_items.sort(key=lambda it: (it['page'], round(it['y0'] / 4) * 4, it['x0']))

    # Limpieza de cohesión de texto (guiones de salto de línea y espacios)
    cleaned_items = []
    for it in raw_items:
        txt = it['text'].strip()
        txt = re.sub(r'(\w+)-\s+(\w+)', r'\1\2', txt)
        txt = re.sub(r'\s+', ' ', txt)
        if not txt:
            continue

        if cleaned_items and cleaned_items[-1]['level'] == it['level'] and cleaned_items[-1]['page'] == it['page'] and abs(it['y0'] - cleaned_items[-1]['y0']) < 22:
            cleaned_items[-1]['text'] += ' ' + txt
        else:
            cleaned_items.append(it)

    # Construir Markdown optimizado para NotebookLM
    lines = [
        f"# Resumen de Apuntes: {os.path.basename(pdf_path)}",
        "> *Documento estructurado por colores para NotebookLM.*",
        "> *📌 #8E7CC3 = Título | 🏷️ #FFE599 = Subtítulo | 🔴 #FF9900 = Concepto Importante | 🟠 #F9CB9C = Información Relacionada | 🟣 #D9D2E9 = Información Adicional*",
        "",
        "---",
        ""
    ]

    counts = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}

    for it in cleaned_items:
        lvl = it['level']
        txt = it['text'].strip()
        if not txt:
            continue

        counts[lvl] = counts.get(lvl, 0) + 1

        if lvl == 1:
            # Título dentro de la unidad
            lines.append("")
            lines.append(f"## 📌 [TÍTULO] {txt}")
            lines.append("")
        elif lvl == 2:
            # Subtítulo temático
            lines.append("")
            lines.append(f"### 🏷️ [SUBTÍTULO] {txt}")
            lines.append("")
        elif lvl == 3:
            # Concepto importante
            lines.append("")
            lines.append(f"#### 🔴 [CONCEPTO IMPORTANTE] {txt}")
            lines.append("")
        elif lvl == 4:
            # Información relacionada
            lines.append(f"- 🟠 [Información Relacionada]: {txt}")
        elif lvl == 5:
            # Información adicional o secundaria
            lines.append(f"  - 🟣 [Información Adicional]: {txt}")

    content = "\n".join(lines)
    with open(output_md, 'w', encoding='utf-8') as f:
        f.write(content)

    print("\n✅ Resumen generado exitosamente:")
    print(f"   - 📌 Títulos (Nivel 1):                 {counts[1]}")
    print(f"   - 🏷️ Subtítulos (Nivel 2):              {counts[2]}")
    print(f"   - 🔴 Conceptos Importantes (Nivel 3):   {counts[3]}")
    print(f"   - 🟠 Información Relacionada (Nivel 4): {counts[4]}")
    print(f"   - 🟣 Información Adicional (Nivel 5):   {counts[5]}")
    print(f"   - 📁 Guardado en: {os.path.abspath(output_md)}")
    print("=" * 70 + "\n")
    return True


def find_default_pdf():
    """Busca automáticamente un archivo PDF en input/ o en el directorio actual."""
    if os.path.exists(INPUT_DIR):
        input_pdfs = [os.path.join(INPUT_DIR, f) for f in os.listdir(INPUT_DIR) if f.lower().endswith('.pdf')]
        if input_pdfs:
            return input_pdfs[0]

    local_pdfs = [f for f in os.listdir('.') if f.lower().endswith('.pdf')]
    if local_pdfs:
        return local_pdfs[0]

    return None


def main():
    parser = argparse.ArgumentParser(
        description="Extrae y organiza apuntes en PDF para NotebookLM según 5 colores de estudio."
    )
    parser.add_argument("pdf", nargs="?", default=None, help="Ruta al archivo PDF (si se omite, busca en input/)")
    parser.add_argument("-o", "--output", default=None, help="Archivo Markdown de salida (por defecto en output/)")
    parser.add_argument("--start-page", type=int, default=None, help="Página inicial")
    parser.add_argument("--end-page", type=int, default=None, help="Página final")
    parser.add_argument("-c", "--calibrate", action="store_true", help="Inspecciona los colores detectados")

    args = parser.parse_args()

    target_pdf = args.pdf
    if not target_pdf:
        target_pdf = find_default_pdf()

    if not target_pdf or not os.path.exists(target_pdf):
        print("\n❌ No se especificó ningún archivo PDF o no se encontró en 'input/'.")
        print("💡 Opciones:")
        print("   1. Coloca tu PDF en la carpeta 'input/' y ejecuta:")
        print("      python extraer_apuntes.py")
        print("   2. O especifica la ruta:")
        print("      python extraer_apuntes.py \"ruta/a/tu_archivo.pdf\"\n")
        sys.exit(1)

    if args.calibrate:
        calibrate_document(target_pdf, start_page=args.start_page or 1, end_page=args.end_page)
        return

    # Ruta de salida por defecto en output/
    if args.output:
        output_file = args.output
    else:
        base_name = os.path.splitext(os.path.basename(target_pdf))[0]
        output_file = os.path.join(OUTPUT_DIR, f"{base_name}_resumen.md")

    extract_study_notes(
        target_pdf,
        output_file,
        start_page=args.start_page or 1,
        end_page=args.end_page
    )


if __name__ == "__main__":
    main()
