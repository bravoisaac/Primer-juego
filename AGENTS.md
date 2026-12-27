# Instrucciones del proyecto

Antes de planificar, instalar herramientas o modificar el proyecto, lee por completo `PLAN_DESARROLLO_SOULSLIKE.md`.

Usa ese archivo como fuente principal del alcance, el orden de trabajo, el estado actual y las decisiones pendientes. Al completar una tarea importante, actualiza sus casillas, el mapa dinámico, el estado actual y el registro de decisiones.

No amplíes el alcance hacia un mundo abierto, multijugador o contenido masivo sin autorización explícita del usuario.

## Arte y modelos 3D

Aplica automáticamente la skill `tenfe-blender` en tareas 3D. La copia del repositorio está en `Tools/Blender/Skill/tenfe-blender/SKILL.md`. Consulta `Docs/BLENDER_3D.md`.

- Inspecciona referencias visuales antes de modelar. Documenta origen y permisos. Mantén proporciones métricas, buena silueta, detalles geométricos, curvas y biseles adecuados al basalto, bronce y eclipse del santuario. Evita modelos genéricos, excesivamente cúbicos o simples.
- Conserva originales, edita copias y pide autorización para reemplazos. Separa Blender, exportaciones, referencias, texturas, materiales, animaciones y renders. Usa Python, Geometry Nodes y modificadores editables donde convenga. Blender y MCP son herramientas de desarrollo exclusivamente locales. Sin servicios de pago.
- Revisa topología, normales, UV, materiales PBR, escala, pivote y canales de textura. En modelos articulados valida rig, pesos, animación y deformaciones. Optimiza texturas, materiales compartidos, instancias, modularidad, generación procedural, colisión simple y LOD según los presupuestos de la guía.
- Renderiza y examina cada modelo desde frente, perfil, dorso y tres cuartos. Corrige defectos y repite la revisión antes de integrar. Reimporta el FBX. Prueba cada etapa y valida la escala, el rendimiento, las colisiones y las transiciones dentro de Unity. Documenta cualquier prueba pendiente.
- Respalda configuraciones antes de cambiarlas y conserva Ollama y demás servidores. Pide autorización si se necesitan privilegios administrativos.
