## Resumen

Construí pi-hub como runtime autoalojado para agentes Pi que tienen trabajo más allá de un chat puntual. Cada agente conserva sus sesiones, su configuración de modelo y su espacio de trabajo. El operador puede administrarlos desde un panel o integrar la misma API con sus propias herramientas.

## El problema

Una sesión de terminal sirve para lanzar un encargo. Deja de ser suficiente cuando hay varios agentes y más de una conversación por agente. Al volver al panel o abrir Telegram, el operador necesita saber qué contexto está usando. Y si se interrumpe una petición, no puede asumir que el agente ya está listo para empezar otra.

## Mi enfoque

Separé **operar el runtime** de **ejecutar un agente**. El Manager es el punto de entrada y supervisa el ciclo de vida; un Runner se ocupa de un agente concreto. La superficie web y Telegram se apoyan en un catálogo común de sesiones, pero no se pisan la conversación seleccionada.

## Funcionalidades

- **Agentes persistentes.** Asigna modelo, espacio de trabajo y configuración a cada perfil; vuelve después a sus conversaciones.
- **Operación desde panel o API.** Gestiona el runtime y el ciclo de vida sin conocer el PID ni el puerto interno de cada agente.
- **Canales independientes.** Usa el panel web y añade Telegram si lo configuras. Cambiar de sesión en un canal no cambia la selección del otro.
- **Control de turnos.** No se admiten dos turnos simultáneos en el mismo agente. Si se corta la conexión HTTP, el Manager pide cancelar y espera a que el Runner cierre el turno antes de admitir otro.

## Decisiones de ingeniería

- **Un contrato exterior.** El panel consume la API versionada del Manager. El enlace WebSocket al Runner queda detrás de esa frontera; los clientes no acoplan su integración a un proceso concreto.
- **Persistir antes de confiar en una conexión.** El catálogo de sesiones y el registro de turnos viven en SQLite. Tras reiniciar, el Manager contrasta lo registrado con el estado del Runner y cierra turnos huérfanos, sin fingir que puede recuperar un stream perdido.
- **Autoalojado por diseño.** La instalación deja en manos del operador los proveedores de modelos, las credenciales y los datos. No hay un panel SaaS público al que entregar los agentes.

## Arquitectura

El panel intercambia peticiones y eventos con el Manager. El Manager conecta con los Runners por un canal interno. Cada Runner usa Pi para ejecutar el turno y mantiene los archivos de sesión del agente; el Manager conserva el catálogo y el estado de control.

{{ARCHITECTURE}}

## Stack

Node.js y TypeScript; Pi en los Runners; SQLite para el estado del Manager; HTTP/SSE hacia el panel, WebSocket interno y despliegue con Docker o systemd.

## Retos técnicos

- **Diferenciar sesión, turno y conexión.** Una conversación puede contener varios turnos y una conexión puede cerrarse antes de que termine el actual. Mezclar esas identidades provoca duplicados o cancelaciones accidentales.
- **Actualizar sin perder el contexto anterior.** El catálogo puede adoptar la sesión histórica principal sin mover sus archivos; los historiales anteriores que no representan sesiones retomables no se presentan como tales.

## Resultado

La versión de referencia **v0.12.0** hace de las sesiones una parte explícita del runtime: catálogo durable, selección por canal y control de concurrencia por agente. Puedes revisar la API, instalarlo con Docker y operar una instancia propia. La landing muestra el flujo de control; no expone un runtime abierto.

## Enlaces

- [Landing de pi-hub](https://ipepio.github.io/project-landings/pi-hub/)
- [Instalación con Docker](https://github.com/ipepio/pi-hub/blob/v0.12.0/README.md#instalación-rápida-con-docker)
- [API del Manager](https://github.com/ipepio/pi-hub/blob/v0.12.0/docs/manager-api-v1.md)
- [Catálogo de sesiones](https://github.com/ipepio/pi-hub/blob/v0.12.0/docs/agent-sessions.md)
- [Release v0.12.0](https://github.com/ipepio/pi-hub/releases/tag/v0.12.0)
- [Repositorio](https://github.com/ipepio/pi-hub)
