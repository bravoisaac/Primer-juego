# Taller 3D de Ten Fe · 27 de diciembre de 2026

## Entorno de desarrollo local

Blender 5.2.2 LTS ya estaba en Program Files. Se usó su Python 3.13.13 para instalar uv 0.14.0 de PyPI en `%LOCALAPPDATA%\TenFe3D\bin\bin\uv.exe`. Este entorno privado conserva el PATH existente. Desde la raíz del repositorio de [MCP for Blender](https://github.com/ahujasid/mcp-for-blender), revisión ed60f22a78d1a30e57178622092dcb6bda0fa9e6, se ejecutó `uv sync --frozen --no-dev --python 3.13 --managed-python`. Servidor 2.7.0, Python 3.13.18 y mcp 1.29.0 en `%LOCALAPPDATA%\TenFe3D\repo\.venv`. Complemento comunitario GPL-3.0-or-later, fuera del videojuego. PyYAML 6.0.5 aislado en validation para validar la skill. Sin cambios en Ollama, licencias ni servicios de pago.

1. Inicia [BlenderLocal.cmd](../Tools/Blender/MCP/BlenderLocal.cmd) con doble clic. Se abre Blender con preferencias temporales y el componente de comunicación de addon.py. Puedes abrir el .blend desde esa instancia. Blender normal queda desconectado. Cierra la sesión local al terminar.
2. Reinicia Codex para recargar el servidor y la skill. Comprueba `codex mcp get blender` en tu cuenta. Pide leer la escena con get_scene_info. Solo se habilitan esa consulta y execute_blender_code. El servidor usa stdio, BLENDER_MCP_SAFE_MODE=1, DISABLE_TELEMETRY=true y el socket IPv4 127.0.0.1 puerto 19876. No publiques el puerto. El socket local carece de autenticación y otros procesos locales pueden acceder mientras esté abierto. El filtro de Python de MCP no sustituye el aislamiento. Trabaja con fuentes de confianza.
3. Prueba realizada con Blender gráfico oculto de fábrica. El complemento rechaza el modo -b. En la instancia temporal se pasó `-- --tenfe-probe` después del script local.py y se ejecutó MCP/probe.py con el Python del entorno. El cliente MCP leyó la entrada real de Codex, escribió TenFeLocal y consultó la escena. Blender respondió 5.2.2 LTS y devolvió el nombre, la cámara, la luz y la malla. Se comprobó la escucha exclusiva en loopback y el cierre. No ejecutes probe.py en un proyecto abierto porque cambia el nombre de escena. Registros en la carpeta privada probe.log y blender.log.
4. Respaldos previos en `%LOCALAPPDATA%\TenFe3D\config.before.toml` y `AGENTS.before.md`. Para desactivar solo esta integración cierra BlenderLocal y usa `codex mcp remove blender`. Compara antes de restaurar un respaldo completo para conservar cambios posteriores. La skill reside en `~/.codex/skills/tenfe-blender` y su copia versionada en Tools/Blender/Skill.

## Flujo por recurso

Usa Art3D/<activo>/References, Blend, Materials, Textures, Animations cuando proceda, Exports y Renders. Cada versión nueva debe preservar el original. Para Eclipse se tomó la captura propia Unity/TenFe/Docs/Validation/atmosfera_templo.png, reducida en References/Templo.jpg. Malla y materiales originales hechos localmente. El anillo, el sol oscuro y la pátina siguen la dirección del templo. Se corrigieron los apoyos del pedestal y se distinguió el frente con una rosa de bronce. Cuatro vistas revisadas en Cycles.

- `forge.py` incorpora referencia empaquetada, materiales Principled reutilizables, instancias enlazadas, UV, auditoría y estudio de iluminación. Ajusta la cámara a la escala de cada modelo.
- `workshop.py` ofrece from_mask para perfiles de revolución continuos blancos sobre negro, copy_for_edit para mallas independientes, static_lods para evaluar modificadores y reducir copias sin rig, terrain para una retícula con relieve editable mediante Geometry Nodes y patina para dos texturas de 512 píxeles. BronzeColor usa sRGB y MetalSmooth usa datos lineales con metal en R y suavidad en A. Son muestras reutilizables. Eclipse utiliza cuatro materiales escalares y evita cargar texturas adicionales. Activa mipmaps y compresión de plataforma al importar mapas. Evalúa 512–1024 para accesorios y 2048 para protagonistas antes de subir resolución.
- Para armas comprueba empuñadura, pivote y escala. Para módulos de arquitectura encaja bordes en una cuadrícula, instancia unidades repetidas y prueba las juntas. Para vehículos separa ruedas y piezas móviles con ejes locales. Para anatomía, criaturas y formas libres emplea vistas alineadas, modelado y retopología manual asistidos por Python. El perfil de revolución no reconstruye una forma arbitraria desde una fotografía.
- Para un personaje parte de copias de los patrones en rig_gilded_sentinel.py, sentinel_motion.py y polish_gilded_animations.py. Adapta huesos, pesos normalizados y acciones al cuerpo. No ejecutes generadores del centinela sobre otros originales. Comprueba contacto, ciclos, deformación y movimiento de raíz. Exporta copia FBX con malla, armature, clips y sin huesos terminales añadidos. El accesorio estático no requiere rig.
- Límites iniciales por malla LOD0 en triángulos, revisables con medición. Accesorio 12 000, arma 18 000, módulo 24 000, terreno 32 000 por sección, vehículo 45 000, personaje 60 000 y criatura 65 000. Para LOD inferiores busca aproximadamente 55 % y 25 %, preservando contorno, UV y animación. Prefiere primitivas de colisión. No importes archivos .blend a Unity.

## Reproducción y validación

Desde la raíz en PowerShell. El primer comando de Blender regenera las salidas de Eclipse, por lo que hay que conservar en otra versión cualquier edición manual previa.

```powershell
$b = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
& $b -b --factory-startup --python-exit-code 1 -P Tools/Blender/eclipse.py
```

Revisa frente, perfil, dorso y tres cuartos. Publica la exportación revisada en Unity/TenFe/Assets/Resources/TenFe/Eclipse.fbx solo con autorización para reemplazar la versión integrada. Para validar la entrega existente basta la siguiente prueba, que regenera las texturas de demostración.

```powershell
& $b -b --factory-startup --python-exit-code 1 -P Tools/Blender/check_forge.py
```

Resultado comprobado en Blender. FBX 7400 idéntico al archivo de Unity, pivote de base, altura mundial 2,129 m, tres mallas de 7420, 4484 y 1912 triángulos. Cuatro materiales por nivel, islas UV con área, aristas cerradas y tamaños comprobados tras conversión de ejes. También se probaron la generación por máscara, copia independiente, instancias, reducción, texturas y terreno de 96 × 96 vértices.

GameSession.Start crea dos instancias junto al primer altar. EclipseRelic prepara materiales Standard compartidos, instancing, LODGroup a 20 %, 8,5 % y 1,2 % de altura en pantalla y colisiones de cápsula y caja. No se incorpora Blender al ejecutable.

La compilación C# independiente pasó. Unity 6000.3.26f1 devolvió 198 antes de importar por falta de licencia. Tras activar la licencia del editor en Unity Hub, ejecuta `Unity/TenFe/Validar.ps1` desde PowerShell. Busca la comprobación Eclipse en Docs/Validation/runtime.txt y «Eclipse spawn frame ms» en Logs/runtime.log dentro del proyecto Unity. Se registran mediana y percentil 95 de 90 fotogramas, con límite de 60 FPS. Es una muestra de arranque. Para estimar el coste real compara la misma cámara y recorrido con y sin los relicarios a 1080p, sin límite de FPS, en el Profiler. Comprueba iluminación, transiciones, cámara, interacción y paso libre alrededor del altar. No hay mediciones ni validación de ejecución de esta versión todavía.
