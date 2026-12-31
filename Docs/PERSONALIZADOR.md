# Forja del peregrino

## Umbría

La base 7 usa v03. Para recuperar las medidas neutras elige Umbría y Restablecer. Consulta Art3D/Heroina/v03/LEEME.md y Cotas.md. Las notas de v02 documentan la versión archivada.

La versión v02 usa las tablas de medidas facilitadas por el usuario. Para ver la forma neutra, selecciona Umbría y pulsa Restablecer. Los ajustes guardados pueden alterar las dimensiones. La comprobación del FBX articulado está en Art3D/Heroina/v02/Cotas.md.

La base 7 se abre por defecto si no hay perfil guardado. Elige Umbría · Protagonista para cambiar desde otra base. Rostro y Cuerpo ofrecen seis ajustes cada uno. El peinado y la ropa son fijos. El atlas incluye la mirada y parte del sombreado. No hay parpadeo ni gestos faciales animados. Ver lámina muestra cuatro ángulos del mismo personaje.

Consulta Art3D/Heroina/v01/LEEME.md para reconstruir el modelo y distinguir el esqueleto exportado del controlador del juego.

## Aren y Nara

La versión v02 se inspira en el retrato cobrizo aportado por el usuario para este proyecto. No se incluye la imagen de referencia en la distribución. Los scripts ahora escriben en Art3D/Protagonistas/v02. Se mantiene v01 como archivo histórico. Nara usa los índices 6 de cabello e iris. Para recuperar los nuevos valores desde un perfil antiguo, exporta primero tus ajustes y pulsa Restablecer con Nara seleccionada. Los tonos anteriores mantienen sus índices. Aren tiene 54448, 29946 y 13611 triángulos en sus tres niveles de detalle y Nara tiene 57768, 31771 y 14442.

En el editor selecciona Aren · Sol o Nara · Luna. Los perfiles usan body 5 y 6. El nombre y 19 parámetros quedan disponibles. Los personajes derivan de Peregrino y de la referencia de proporciones del usuario, con motivos originales de eclipse. El vestuario se pinta sobre el cuerpo. El editor usa un material procedural y el FBX una textura proyectada que repite el emblema detrás.

Desde la raíz, ejecuta Blender con --background --factory-startup --disable-autoexec --python Tools/Blender/protagonistas.py y luego con Tools/Blender/revisar_protas.py. Requiere Node.js y el paquete Pilgrim.bytes. La generación escribe en Art3D/Protagonistas/v01, por lo que debes editar copias o cambiar la versión antes de regenerar. Usar solo con el código local revisado de creator.html.

Los .blend incluyen tres niveles de detalle. Aren tiene 53248, 29285 y 13312 triángulos. Nara tiene 54688, 30078 y 13671. Los FBX incluyen el nivel principal, UV, textura incrustada y 12 claves relativas, sin esqueleto ni animaciones. La animación y colisión del juego siguen dependiendo del controlador de Unity. Verificar deformaciones, materiales y rendimiento tras activar Unity.

Referencias técnicas consultadas en el manual de Blender sobre [claves de forma](https://docs.blender.org/manual/id/dev/animation/shape_keys/introduction.html) y [reducción de mallas](https://docs.blender.org/manual/id/5.1/modeling/modifiers/generate/decimate.html). Se comprobó MCP con una escena temporal en 127.0.0.1 y uv 0.14.0 sin modificar la configuración.

## Bases de estudio y anime

Abre Personalizador.html en un navegador con WebGL 2. Selecciona Anime · Hombre o Anime · Mujer, ajusta el rostro y el cuerpo y elige pelo y colores. Ver lámina reúne las dos variantes del estilo elegido. Guardar conserva el perfil activo en el navegador. Usa Exportar para conservar cada personaje por separado.

El campo body del JSON versión 1 admite fantasía (0 o ausente), estudio masculino y femenino (1 y 2) y anime masculino y femenino (3 y 4). Pilgrim.bytes incluye tras las fibras dos matrices de desplazamientos XYZ de 16 bits por vértice. Las variantes anime deforman estas bases en memoria y aplican sombras escalonadas. No requieren instalar Blender para jugar.

La imagen facilitada por el usuario se utilizó como guía visual de postura, ropa y vistas para este proyecto, sin redistribuirla. Los modelos proceden de la malla de Peregrino. La lámina Anime.png se generó en WebGL. La iluminación del material de Unity puede diferir y queda pendiente verificarla dentro del juego.

## Mezclar y comparar

Los tres retratos cargan un arquetipo completo. Para conservar el peinado y los colores, abre **Mezcla**, elige un destino y cambia los porcentajes de rostro y cuerpo por separado. Al 0 % conservas la forma que tenías al empezar la mezcla. Al 100 % usas los seis controles de esa región del destino. Cambiar el destino o volver a la pestaña toma la forma actual como punto de partida. Se guardan las proporciones resultantes en los 19 valores del formato anterior.

Mantén **Comparar** en el navegador para ver la última apariencia guardada o la inicial de la sesión. Suelta para volver a tu edición. Pulsa **Estudio** para alternar entre luz de estudio, ocaso y día. Las luces no modifican el perfil. [Ver los arquetipos](../Art3D/Peregrino/Arquetipos.png).

## Referencias y materiales

La mezcla regional se inspira en las [herramientas de edición de MetaHuman](https://dev.epicgames.com/documentation/metahuman/metahuman-creator-head-and-body-tools-in-unreal-engine?application_version=5.9) y usa desplazamientos ponderados como las [formas relativas de Blender](https://docs.blender.org/manual/en/5.0/animation/shape_keys/introduction.html). Se consultó la [guía de materiales para personajes de Epic](https://dev.epicgames.com/documentation/en-us/unreal-engine/digital-humans?application_version=4.27) para separar el tratamiento de ojos, cabello y piel. Toda la geometría y los efectos se generan localmente, sin importar activos de esas fuentes.

El generador añade al final de Pilgrim.bytes cuatro bytes de visibilidad por vértice y dos de coordenadas de mechón. Calcula 28 rayos por vértice seleccionado y peinado en la zona superior del modelo base. Es una aproximación estática que no vuelve a calcular sombras para cada combinación de rasgos. Regenera el paquete y el HTML juntos. Las pecas y el detalle fino del iris corresponden al visor WebGL. La versión de Unity tiene su propio sombreado y sigue pendiente de comprobación en el motor.

Abre [Personalizador.html](../Personalizador.html) en un navegador con WebGL 2. No requiere servidor ni conexión. Elige uno de tres arquetipos o ajusta individualmente el rostro, el cuerpo, el cabello y los colores. Usa los botones de encuadre, arrastra para girar y mueve la rueda para acercar. La personalización es estética.

**Guardar** recuerda un personaje en el almacenamiento local de ese navegador para ese archivo. **Exportar** descarga TenFe-personaje.json. Conserva un archivo por personaje para cambiar de equipo, mover el editor o usar otra sesión. **Importar** permite revisar el resultado antes de guardar. **Restablecer** recupera los rasgos base conservando el nombre. El historial de deshacer dura hasta cerrar o recargar la página.

## Integración preparada para Unity

La compilación de Windows anterior todavía no contiene el menú. Tras compilar la versión nueva, pulsa Esc y elige Personalizar personaje. Puedes editar directamente o pulsar Importar para leer el archivo exacto `%USERPROFILE%\Downloads\TenFe-personaje.json`. Si el navegador añade un número, coloca el perfil elegido con ese nombre en la ruta indicada. El botón Confirmar escribe la apariencia en la partida. Cancelar o Esc descartan los cambios de la sesión. El editor de navegador y el juego no se sincronizan automáticamente.

Se mantienen el controlador y los valores de combate. Al confirmar, la malla personalizada pasa a ocupar el lugar del modelo provisional en pantalla. Se conservan sus objetos originales en la escena. Se reutilizan los movimientos del cuerpo, brazos y piernas. El ajuste del arma y el escudo, el movimiento de los hombros y la compatibilidad de la partida requieren prueba en Unity.

## Desarrollo

Desde la raíz, para regenerar ambos recursos a partir de la base local y la plantilla del editor, ejecuta en PowerShell

```powershell
& 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe' -b --factory-startup --python-exit-code 1 -P Tools/Blender/rostros.py
```

La geometría parte de Art3D/Peregrino/v02/Blend/Peregrino.blend, con las referencias internas del templo y las proporciones del proyecto. El generador conserva la fuente. Los vértices de reposo y los desplazamientos se codifican a 0,1 mm, con índices de 16 bits y selección de piezas por peinado, barba y marcas. La ropa se colorea en coordenadas de reposo. No se necesitan imágenes externas ni licencias de activos nuevos.

El perfil JSON de versión 1 usa name de hasta 20 caracteres y values de 19 enteros. Los doce primeros son mandíbula, pómulos, nariz, separación ocular, altura de cejas, boca, hombros, cintura, piernas, corpulencia, cabeza y estatura (0 a 100, neutro 50). Siguen peinado (0 a 3), barba (0 o 1), tonos de piel, pelo, iris y tela (0 a 5) y marcas (0 o 1).

La prueba de navegador usó Chromium local y SwiftShader. La suite de Windows incorpora cancelación, valores inválidos, serialización y variación de mandíbula. Ejecutar Unity/TenFe/Validar.ps1 con licencia activa y revisar también una partida anterior y otra personalizada antes de considerar validada la integración.
