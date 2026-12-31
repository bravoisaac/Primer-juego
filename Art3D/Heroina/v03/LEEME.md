# Umbría v03

Las láminas de torso, extremidades y rostro facilitadas para el proyecto y las tablas de la ficha avanzada guiaron esta versión. El retrato original sin anotaciones se proyectó sobre la cabeza. Las láminas no se redistribuyen. El símbolo de las extremidades se interpretó como perímetro.

## Archivos

- Blend/Umbria_Mirror.blend permite editar con simetría en X y corte central. La previsualización refleja también los detalles asimétricos del peinado.
- Blend/Umbria.blend conserva la base completa, en metros a escala 1 y en pose A. Los 19 302 cuadriláteros de la malla principal se convierten en 38 604 triángulos en el visor. Los niveles simplificados tienen 21 231 y 9 650 triángulos.
- Blend/Umbria_Rig.blend incluye el esqueleto de 22 huesos y 12 claves relativas. FBX/Umbria_Rig.fbx es la exportación del nivel principal. El controlador actual del juego usa cinco articulaciones y el colisionador anterior.
- Cotas.md contiene las comparaciones neutrales del FBX. Los anillos de las extremidades se miden sobre su propio plano. En las secciones aproximadas se priorizó el contorno. Los brazos, los dedos, el cabello y algunas piezas del cuello se unen visualmente por solapamiento. La malla no es un único sólido estanco. Los dedos se mueven con la mano. Los rasgos internos del rostro usan el atlas y no incluyen animación de expresión.

## Repetición

Desde la raíz del proyecto, usa Blender en segundo plano con --factory-startup --disable-autoexec --python-exit-code 1 --python y ejecuta por orden Tools/Blender/umbria_avanzada.py, umbria_rig_v03.py y medir_umbria_v03.py. El primer script necesita el argumento -- seguido de la ruta al retrato original de 1774 × 887. Las copias de Scripts son para archivo. Los programas escriben en v03, por lo que debes trabajar sobre copias si editas a mano.

Después de la revisión visual, copia Umbria.bytes a Unity/TenFe/Assets/Resources/TenFe/UmbriaV03.bytes y reconstruye Personalizador.html con la plantilla de Tools/Blender/creator.html y los paquetes Pilgrim.bytes y UmbriaV03.bytes en base64. Queda pendiente verificar la ejecución del juego con licencia activa.
