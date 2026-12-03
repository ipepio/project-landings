## Resumen

Hice Inkline para escribir documentación en Markdown y entregarla sin cambiar de herramienta. El mismo archivo sirve para redactar un README, revisar cómo queda una nota técnica y generar un documento que pueda corregir alguien que trabaja en Word. Inkline reúne esas tres tareas sin adoptar un formato de proyecto propio ni mover los archivos a un servicio.

## El problema

Markdown es fácil de versionar y reutilizar, pero no todo el mundo que lee el resultado trabaja con Markdown. Saltar entre un editor, un visor y un conversor añade copias y pasos justo cuando lo que importa es revisar el documento.

## Mi enfoque

Mantuve el `.md` como **fuente de trabajo**. La lectura, la edición y la vista dividida son maneras de abrir un mismo archivo, no procesos separados. La exportación genera una copia para el destinatario: nunca se convierte en el documento que hay que mantener.

## Funcionalidades

- **Visor, editor y vista dividida.** Cambia de modo según estés leyendo, escribiendo o contrastando el resultado.
- **Carpetas y grupos de edición.** Abre archivos locales, recupera recientes y consulta una referencia en el segundo grupo. Si abres el mismo documento en ambos, los cambios se reflejan en las dos vistas.
- **Documentación técnica.** Markdown estilo GitHub, bloques de código con Shiki y diagramas Mermaid en la vista previa.
- **Salidas para personas que no usan Markdown.** Exporta HTML autónomo, DOCX u ODT; conserva el Markdown para editarlo o versionarlo después.

## Decisiones de ingeniería

- **Separar edición de presentación.** CodeMirror edita el texto; markdown-it lo analiza; Shiki y Mermaid enriquecen la vista. Esto deja que la UI cambie de modo sin transformar el archivo fuente.
- **Exportar estructura, no una captura.** Para DOCX y ODT, Inkline construye un modelo de bloques y Rust genera paquetes de oficina nativos. Encabezados, listas y tablas siguen siendo editables, aunque no se promete que reproduzcan cada detalle visual de la vista web.
- **Tratar el guardado como una operación nativa.** El escritorio usa escritura y reemplazo atómicos. La demo web conserva el flujo de edición y vista previa con un ejemplo, pero no se presenta como sustituto del acceso a archivos del escritorio.

## Arquitectura

Tauri gestiona el acceso a los archivos. En la interfaz, el Markdown editado alimenta el render y la exportación. La vista previa usa Shiki y Mermaid; las salidas de oficina construyen su propio documento a partir de la estructura analizada.

{{ARCHITECTURE}}

## Stack

Tauri 2 y Rust, React y TypeScript, CodeMirror 6, markdown-it, Shiki y Mermaid.

## Retos técnicos

- **Dos grupos sin duplicar el documento.** Cada grupo conserva su vista y pestañas; ambos ven la misma edición cuando apuntan al mismo archivo.
- **Exportar desde varios sistemas.** El escritor de oficina genera DOCX y ODT en Rust, sin depender de que el equipo tenga Word, LibreOffice o Pandoc instalado.

## Resultado

La demo pública permite abrir un documento de muestra, editarlo y cambiar a vista dividida antes de instalar. Para trabajar con tus carpetas y exportar a formatos de oficina, la release **v0.3.2** ofrece builds de escritorio para macOS Apple silicon, Windows x64 y Linux x64.

## Enlaces

- [Landing: del archivo a la entrega](https://ipepio.github.io/project-landings/inkline/)
- [Demo interactiva](https://inkline.ipepio.com/app/)
- [Web oficial](https://inkline.ipepio.com/)
- [Descargas](https://github.com/ipepio/inkline-md/releases/latest)
- [Repositorio](https://github.com/ipepio/inkline-md)
