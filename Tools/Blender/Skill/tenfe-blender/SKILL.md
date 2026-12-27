---
name: tenfe-blender
description: Crear, editar, optimizar, renderizar o integrar arte 3D para Ten Fe con Blender, Python, MCP local y Unity. Usar para personajes, criaturas, armas, vehículos, estructuras, accesorios, terrenos, animaciones, UV, PBR o LOD. Excluir ajustes de jugabilidad sin cambios de arte.
---

Lee AGENTS.md y el plan completo en la raíz de Ten Fe antes de planificar. Consulta Docs/BLENDER_3D.md para rutas, comandos y límites. Conserva los originales. Explica el recurso, los archivos y los riesgos.

1. Examina imágenes del proyecto o del usuario y registra su procedencia. Define vistas, escala métrica, silueta, pivote y medidas frente al jugador. Usa una máscara ortográfica para perfiles de revolución. Para formas libres modela con referencias alineadas y varias vistas.
2. Trabaja en Art3D/<nombre> en una copia versionada. Usa Tools/Blender/forge.py y workshop.py desde Blender. Para edición interactiva comprueba get_scene_info en la sesión local iniciada con BlenderLocal.cmd. Nunca actives servicios externos. Para generación repetible usa procesos nuevos con --factory-startup. No ejecutes scripts de reinicio en una sesión abierta.
3. Construye formas legibles con curvas, biseles y ritmo de detalle. Reutiliza instancias, módulos y materiales. Aplica modificadores en la copia exportable. Comprueba normales, topología, UV, densidad y canales PBR. Para seres articulados revisa pesos, deformación y ciclos con las herramientas de rig y animación del proyecto antes de exportar.
4. Genera LOD decrecientes, colisión simple y cuatro renders. Revisa visualmente cada vista, corrige y vuelve a renderizar. Reimporta FBX y contrasta medidas mundiales, materiales, UV y triángulos. Para Eclipse ejecuta check_forge.py. Para otro activo adapta las aserciones y el encuadre.
5. Integra solo tras la revisión, sin reemplazar activos existentes. Comprueba el importador, distancias de LOD, cámara, colisión, recorridos y tiempo de cuadro en Unity. Registra resultados en el plan y separa claramente validación Blender, compilación C# y ejecución real.
