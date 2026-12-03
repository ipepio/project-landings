## Resumen

Construí Nabla para trabajar con un agente de código sin abandonar el proyecto cada vez que hay que comprobar una respuesta. La conversación comparte ventana con los archivos, el terminal, el navegador y un editor de documentos. El valor no está en tener otro chat: está en poder pasar de un encargo a un cambio revisado y retomar el trabajo con el contexto a mano.

## El problema

Un «ya está» no demuestra que un cambio funcione. Cuando la conversación vive en una app, los tests en otra y la preview en otra, reconstruir qué se hizo y con qué resultado cuesta tiempo, sobre todo al alternar proyectos.

## Mi enfoque

Tomé el **espacio de trabajo** como unidad de producto. Cada proyecto reúne sus sesiones y herramientas; al volver, sus terminales y pestañas pueden seguir donde estaban. Reutilicé Pi para ejecutar el agente en lugar de construir un segundo motor de conversación, modelos y herramientas.

## Funcionalidades

- **Encargo y revisión juntos.** Conversa con el agente, inspecciona el cambio en archivos y ejecuta las comprobaciones en el terminal integrado.
- **Navegador con varias pestañas.** Abre la preview, documentación y pantallas autenticadas sin sustituir el contexto de la sesión.
- **Worktrees desde el escritorio.** Crea un checkout enlazado y úsalo como otro espacio de trabajo para probar sin mezclar cambios con el repositorio principal.
- **Documentos editables.** Revisa Markdown en el panel y exporta a DOCX con encabezados, listas y tablas nativas cuando la entrega tiene que seguir siendo editable.
- **Búsqueda de conversaciones.** Localiza un hilo anterior desde el escritorio aunque ya no recuerdes en qué sesión estaba.

## Decisiones de ingeniería

- **Separar interfaz y ejecución.** Vue presenta estados y acciones. Rust controla los procesos hijos y traduce eventos RPC de Pi; una recarga de la interfaz no debe decidir el ciclo de vida del agente.
- **No duplicar la verdad del historial.** Pi conserva las conversaciones como JSONL. SQLite guarda los datos del escritorio e indexa el contenido para búsqueda, sin convertirse en una segunda fuente de transcripciones.
- **Local no significa inferencia offline.** Los espacios y el historial se gestionan en el escritorio; el modelo y el destino de sus peticiones dependen del proveedor configurado.

## Arquitectura

El host nativo conecta dos superficies distintas: por un lado, las herramientas que se usan para revisar; por otro, el proceso Pi de la sesión. El índice local se alimenta del historial y puede reconstruirse.

{{ARCHITECTURE}}

## Stack

Tauri 2 y Rust para el host; Vue 3 y TypeScript para la interfaz; Pi como runtime; SQLite y FTS5 para persistencia del escritorio y búsqueda.

## Retos técnicos

- **Mantener los paneles al cambiar de contexto.** Ocultar una vista del navegador no es destruir su webview: destruirla obligaría a cargar de nuevo la página y podría perder su estado.
- **Aislar un experimento sin perder fluidez.** Los worktrees se registran como espacios propios para que separar un checkout no implique salir de la aplicación para administrarlo.

## Resultado

Nabla es una aplicación de escritorio en evolución, con releases públicas. **v0.4.6** reúne navegador con pestañas persistentes, herramientas por espacio de trabajo y gestión de worktrees. Hay artefactos para macOS Apple silicon, Windows x64 y Linux x64 (`.deb`); la página de releases indica qué ofrece cada versión.

## Enlaces

- [Landing de Nabla](https://ipepio.github.io/project-landings/nabla/)
- [Descargas y notas de versión](https://github.com/ipepio/nabla/releases/latest)
- [Implementación del runtime RPC](https://github.com/ipepio/nabla/tree/v0.4.6/src-tauri/src/rpc)
- [Repositorio](https://github.com/ipepio/nabla)
