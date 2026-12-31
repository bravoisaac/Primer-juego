# Umbría v01

Las dos láminas aportadas por el usuario se utilizaron para este proyecto. La lámina de cuerpo completo orienta las proporciones y la de retrato se proyecta en el atlas. No se presupone permiso de redistribución independiente de las referencias.

Abre Blend/Umbria_Rig.blend para editar la copia articulada. FBX/Umbria_Rig.fbx contiene la malla principal, 22 huesos, UV, el atlas de 2048 × 2048 y doce claves relativas. La versión sin sufijo conserva la forma neutral. Los tres niveles de Blender tienen 56 439, 31 041 y 14 108 triángulos. Los dos simplificados son estáticos respecto a los controles faciales. Las manos se mueven en bloque. La pose de prueba del FBX figura en Renders/PruebaRig.png.

Desde la raíz del proyecto, con Blender 5.2 y Pilgrim.bytes disponible, ejecuta en procesos de fondo separados los siguientes comandos. Guarda las ediciones manuales en otra carpeta antes de regenerar.

```
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python Tools/Blender/umbria.py -- "ruta al retrato original de 1774 por 887.png"
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python Tools/Blender/umbria_rig.py
```

Tras revisar los renders copia Umbria.bytes a Unity/TenFe/Assets/Resources/TenFe y regenera Personalizador.html con Tools/Blender/rostros.py. El juego y WebGL consumen la malla principal y sus deformaciones. Unity usa el controlador de cinco articulaciones existente y el colisionador del jugador. El rig de 22 huesos se entrega aparte para animación. Quedan pendientes probar materiales, animación en combate, colisión y rendimiento en Unity con licencia activa.
