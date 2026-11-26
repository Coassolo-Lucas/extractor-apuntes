# 📚 Extractor y Jerarquizador de Apuntes para NotebookLM

Herramienta en Python para extraer, limpiar y jerarquizar notas de estudio a partir de archivos **PDF exportados desde Google Docs**. Filtra todo el texto de relleno y genera un archivo Markdown limpio (`output/<nombre>_resumen.md`) listo para subir como fuente a [NotebookLM](https://notebooklm.google.com).

---

## 🎨 Código de Colores y Jerarquía de Estudio

El sistema utiliza un esquema de **4 colores de resaltado** bien diferenciados:

| Color en Google Docs | Código HEX | Nivel en Markdown | Significado / Uso |
| :--- | :--- | :--- | :--- |
| **Morado medio** | `#8E7CC3` | `## 📌 [TÍTULO]` | Título dentro de la unidad o tema principal |
| **Naranja** | `#FF9900` | `### 🔴 [CONCEPTO IMPORTANTE]` | Concepto principal o definición clave |
| **Morado claro / Lavanda** | `#B4A7D6` | `- 🟣 [Información Relacionada]:` | Explicaciones y conceptos vinculados |
| **Amarillo claro** | `#FFF2CC` | `  - 🟡 [Información Adicional]:` | Ejemplos, detalles y notas complementarias |

> **Nota:** Cualquier texto que no tenga uno de estos cuatro colores de resaltado es descartado automáticamente.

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

## 🤖 Prompt para NotebookLM

Una vez generado tu archivo en `output/`, súbelo como fuente a NotebookLM y utiliza el siguiente prompt:

```markdown
He subido mis apuntes de estudio filtrados y jerarquizados por colores. Utiliza ÚNICAMENTE la información de esta fuente para generar:

1. MAPA CONCEPTUAL Y ESTRUCTURA:
   - Unidades temáticas: Los "📌 [TÍTULO]".
   - Conceptos clave: Los "🔴 [CONCEPTO IMPORTANTE]".
   - Explicaciones y desarrollo: La "🟣 [Información Relacionada]".
   - Detalles y complementos: La "🟡 [Información Adicional]".

2. GUÍA DE ESTUDIO INTENSIVA:
   - Sintetiza cada tema (📌) estructurando primero los conceptos clave (🔴).
   - Integra las explicaciones asociadas (🟣) y añade las notas adicionales (🟡) como puntos de repaso o examen.

3. QUIZ DE AUTOEVALUACIÓN (10 preguntas con respuestas justificadas al final):
   - 5 preguntas sobre conceptos muy importantes (🔴).
   - 3 preguntas sobre información relacionada (🟣).
   - 2 preguntas sobre datos adicionales o precisiones (🟡).
```
