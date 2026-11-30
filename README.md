# 📚 Extractor y Jerarquizador de Apuntes para NotebookLM

Herramienta en Python para extraer, limpiar y jerarquizar notas de estudio a partir de archivos **PDF exportados desde Google Docs**. Filtra todo el texto de relleno y genera un archivo Markdown limpio (`output/<nombre>_resumen.md`) listo para subir como fuente a [NotebookLM](https://notebooklm.google.com).

---

## 🎨 Código de Colores y Jerarquía de Estudio

El sistema utiliza un esquema de **5 colores de resaltado** bien diferenciados:

| Color en Google Docs | Código HEX | Nivel en Markdown | Significado / Uso |
| :--- | :--- | :--- | :--- |
| **Morado medio** | `#8E7CC3` | `## 📌 [TÍTULO]` | Título dentro de la unidad o tema principal |
| **Amarillo claro** | `#FFE599` | `### 🏷️ [SUBTÍTULO]` | Subtítulo temático o división intermedia |
| **Naranja** | `#FF9900` | `#### 🔴 [CONCEPTO IMPORTANTE]` | Concepto principal o definición clave |
| **Naranja claro / Melocotón** | `#F9CB9C` | `- 🟠 [Información Relacionada]:` | Explicaciones y conceptos vinculados |
| **Morado claro / Lavanda suave** | `#D9D2E9` | `  - 🟣 [Información Adicional]:` | Ejemplos, detalles y notas complementarias |

> **Nota:** Cualquier texto que no tenga uno de estos cinco colores de resaltado es descartado automáticamente.

---

## 📁 Estructura del Proyecto

```text
extractor-apuntes/
├── input/                 <- Coloca aquí tus PDFs exportados de Google Docs
│   └── .gitkeep
├── output/                <- Aquí se guardan los archivos Markdown filtrados
│   └── .gitkeep
├── extraer_apuntes.py     <- Script principal de extracción y jerarquización
├── requirements.txt       <- Dependencias (PyMuPDF)
├── .gitignore
└── README.md
```

---

## 🚀 Instalación Rápida

1. Clona el repositorio o abre la carpeta en tu editor / terminal.
2. Instala las dependencias:

```bash
pip install -r requirements.txt
```

---

## 💻 Modo de Uso

### 1. Uso Automático (Recomendado)
Coloca tu archivo PDF en la carpeta `input/` y ejecuta:

```bash
python extraer_apuntes.py
```
*El script detectará automáticamente el PDF dentro de `input/` y creará el resumen en la carpeta `output/`.*

### 2. Procesar un archivo específico
```bash
python extraer_apuntes.py input/mi_clase.pdf
```

### 3. Filtrar por rango de páginas
```bash
python extraer_apuntes.py input/apuntes.pdf --start-page 1 --end-page 20
```

### 4. Modo Calibración (inspeccionar colores detectados)
```bash
python extraer_apuntes.py input/apuntes.pdf --calibrate
```

---

## 🤖 Prompt para NotebookLM (Síntesis de Alta Densidad)

Una vez generado tu archivo en `output/`, súbelo como fuente a NotebookLM y utiliza el siguiente prompt para obtener un texto integrado, sin relleno y con la mínima cantidad de hojas para estudiar:

```markdown
Actúa como un sintetizador de estudio de alta densidad. Tu único objetivo es redactar un resumen ultracompacto que integre EXCLUSIVAMENTE el texto resaltado de la fuente, eliminando cualquier relleno y reduciendo al mínimo la cantidad de texto a estudiar.

REGLAS ESTRICTAS:
1. CERO INFORMACIÓN EXTERNA: No agregues conceptos, ejemplos ni conocimientos que no estén explícitamente en el documento fuente.
2. CERO RELLENO RETÓRICO: Prohibido usar introducciones ("En esta unidad veremos..."), conclusiones, frases de transición o conectores formales complejos ("cabe señalar", "es importante mencionar", "a continuación").
3. INTEGRACIÓN DIRECTA: Para cada tema, fusiona el concepto clave con su desarrollo y sus detalles en oraciones cortas, precisas y directas al grano.

FORMATO DE SALIDA REQUERIDO:
Por cada "📌 [TÍTULO]":
- Agrupa las secciones correspondientes bajo sus "🏷️ [SUBTÍTULO]".
- Redacta un bloque o párrafo condensado por cada "🔴 [CONCEPTO IMPORTANTE]".
- Integra inmediatamente su "🟠 [Información Relacionada]" y sus precisiones "🟣 [Información Adicional]".
- Usa estilo telegráfico, técnico y directo (sujeto + verbo + dato clave).
```
