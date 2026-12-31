# Umbría v02

Abre Blend/Umbria_Rig.blend para editar el modelo con sus 22 huesos y 12 controles de forma. El archivo sin sufijo contiene la copia sin armadura. Blender usa metros y escala 1. Los tres niveles tienen 56 439, 31 040 y 14 109 triángulos. Los FBX incluyen el nivel principal.

Las dos láminas acotadas y las tablas son referencias del usuario para este proyecto. Se tomó la tabla como fuente numérica y el retrato original sin anotaciones como textura. No se incluyen los originales. La profundidad y anchura de cabeza incluyen la masa principal del peinado. Las medidas de la cara guían la proyección del retrato y no representan controles de animación facial.

Para regenerar en Blender de fondo, sigue el procedimiento de v01 con los scripts actualizados umbria.py y umbria_rig.py. Ejecuta después medir_umbria.py para validar el FBX y escribir Cotas.md. Guarda las ediciones manuales por separado. Tras la revisión visual copia Umbria.bytes como UmbriaV02.bytes en Unity/TenFe/Assets/Resources/TenFe y recompón el HTML con rostros.py.

La versión de juego continúa usando los cinco huesos del controlador del jugador. El esqueleto detallado está en los archivos articulados. Queda pendiente la validación de combate en Unity.
