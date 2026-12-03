## Resumen

Construí pdf2md para recuperar texto y estructura de un PDF sin mandarlo a un servicio. La aplicación distingue páginas con texto legible de páginas que necesitan OCR, reconstruye bloques y deja revisar el Markdown antes de exportar. Es un **prototipo implementado en el repositorio**, todavía sin instalador público.

## El problema

Un PDF conserva el aspecto de una página, no necesariamente el orden en que debería leerse. Copiar y pegar puede entremezclar dos columnas o deshacer una tabla. En una página escaneada no hay caracteres que copiar, aunque visualmente el documento se vea bien.

## Mi enfoque

Decidí **cómo leer cada página antes de decidir cómo escribir el documento**. Si la capa de texto sirve, la aprovecho; si no, rasterizo y paso OCR local. Las dos rutas convergen en un modelo común, de modo que el análisis de estructura y la salida no tengan que distinguir de dónde salió cada fragmento.

## Funcionalidades

- **Visor de PDF y vista previa del resultado.** Navega por el documento y revisa el Markdown generado antes de decidir qué exportar.
- **Extracción y OCR selectivos.** Combina texto nativo y reconocimiento en CPU en un mismo PDF mixto; no aplica OCR a todas las páginas por defecto.
- **Reconstrucción de estructura.** Intenta recuperar orden de lectura, encabezados, listas y tablas en vez de escribir una secuencia plana de líneas.
- **Exportación portátil.** Guarda Markdown con rutas relativas a las imágenes cuando se preservan. El resultado se puede revisar en otro editor o guardar en un repositorio.

## Decisiones de ingeniería

- **Usar PDFium para abrir y analizar.** La aplicación no intenta reinterpretar el formato PDF desde cero. El núcleo Rust extrae o rasteriza y deja el reconocimiento local a los modelos de OCR.
- **Separar OCR, layout y escritura.** Un fallo de orden de lectura se prueba en el análisis de bloques; no se corrige con sustituciones ad hoc al final de la exportación.
- **Diseñar para revisión y cancelación.** El procesamiento informa del avance por página y libera los rásteres temporales. La vista previa importa porque un export no convierte automáticamente en fiable un escaneo difícil.

## Arquitectura

La UI de Vue llama al núcleo a través de Tauri. PDFium analiza las páginas; el texto nativo y el OCR llegan al mismo modelo de documento. El pipeline reconstruye la lectura y produce un resultado que la interfaz muestra antes de guardar.

{{ARCHITECTURE}}

## Stack

Tauri 2, Vue 3 y TypeScript en escritorio; Rust para conversión, PDFium para PDF y PP-OCRv6 en CPU para reconocimiento; salida Markdown estilo GitHub.

## Retos técnicos

- **No confundir dos columnas con una tabla.** El repositorio separa esos casos en documentos sintéticos. Una cuadrícula debe conservar celdas y filas; dos columnas de prosa deben leerse de forma consecutiva.
- **Usar OCR sin degradar lo aprovechable.** En un PDF mixto se quiere conservar el texto digital y reconocer solo la parte que lo necesita; no sustituir todo por una predicción.

## Resultado

En el commit **`b577111`** están implementados el visor, la conversión, la vista previa y la exportación. Ejecuté el núcleo contra el PDF sintético de una tabla: la landing muestra la entrada y el Markdown que produjo, con las filas y columnas conservadas. También pasaron las seis pruebas de regresión de tablas y columnas. No se promete fidelidad tipográfica ni precisión universal: el resultado es Markdown editable para revisar, no un duplicado visual del original.

## Enlaces

- [Landing y ejemplo de tabla](https://ipepio.github.io/project-landings/pdf2md/)
- [Código y arranque local](https://github.com/ipepio/pdf2md#quickstart)
- [PDFs sintéticos de prueba](https://github.com/ipepio/pdf2md/blob/b577111f42a9309242169c143dcbc5d2da518174/fixtures/MANIFEST.md)
- [Implementación del pipeline](https://github.com/ipepio/pdf2md/blob/b577111f42a9309242169c143dcbc5d2da518174/crates/pdf2md-core/src/pipeline/mod.rs)
