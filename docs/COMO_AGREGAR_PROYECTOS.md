# Mantener el perfil de Leon D. Anny

El perfil público lee el `README.md` de la rama `main`. Para revisar la entrega descargable, descomprime el ZIP y abre **Vista.html**. Puedes alternar el tema, pausar la portada y desplegar Breakout. Las imágenes del paquete se abren sin conexión.

## Editar proyectos y tecnologías

Las dos tarjetas principales enlazan al laboratorio universitario de EEG NeuroSync Care y a la aplicación de escritorio StayBill. Esta última usa Java Swing, Maven y MySQL. El enlace a ApiStaybill lleva a la versión cliente-servidor. Los proyectos secundarios tienen enlaces de texto que se pueden editar directamente en el README.

Antes de destacar otro proyecto, comprueba su visibilidad pública, lee la descripción y localiza en el código la función que quieres mencionar. Edita el texto alternativo y el destino junto con la tarjeta. El inventario presenta el entorno de trabajo declarado por Leon. Los nombres que aparecen en cada tarjeta de proyecto se comprueban por separado en sus dependencias.

El contenido, las ondas de EEG, la llave y la composición del inventario se editan en `scripts/build_portfolio.py`. Los contornos de los iconos y sus créditos están en `scripts/portfolio-icons/`. Desde la raíz, genera los archivos de escritorio y móvil con:

```sh
python scripts/build_portfolio.py
```

## Portada y movimiento

La ilustración base se guarda en `art/eclipse/paisaje.jpg`. Se editó la referencia del autor para dejar un sombrero de paja en la roca y una bandera pequeña a su lado. El paisaje, el texto, el sombrero, el mástil y la bandera forman una capa fija. Seis trazos de polvo recorren el disco en un ciclo de 12 segundos. Su trayectoria, fase y brillo están en `scripts/build_cover.py`.

```sh
python scripts/build_cover.py
```

Este generador produce los cuatro SVG autocontenidos en `assets/eclipse/`. Los archivos `portada-quieta.svg` y `portada-movil-quieta.svg` comparten el encuadre de sus variantes animadas. El elemento `picture` del README selecciona la disposición móvil a 600 px y ofrece la variante quieta al navegador cuando el lector prefiere movimiento reducido.

## Datos y juegos

- **Lenguajes.** `scripts/update_stats.py` agrega los bytes de GitHub Linguist de repositorios públicos propios y excluye los forks. Se pueden comprobar los datos por repositorio en [stats.json](../assets/stats.json).
- **Actividad.** La fuente es el calendario que GitHub muestra a visitantes anónimos. [calendar.json](../assets/calendar.json) guarda las fechas y sus recuentos. La gráfica cuenta días distintos con al menos una contribución en cada una de las últimas 16 semanas completas, de lunes a domingo.
- **Snake.** Platane calcula el recorrido sobre el calendario de la cuenta. El flujo existente actualiza `output/github-snake.svg` y `output/github-snake-platane.svg`. El README carga el primero desde la rama de salida. El ZIP incluye una copia local para verlo sin conexión.
- **Breakout.** Cada ladrillo representa una fecha con actividad en una ventana de trece semanas. El generador simula rebotes en la paleta, paredes y ladrillos, y registra el instante del impacto. El juego comparte la instantánea de fechas con la gráfica semanal.

Para actualizar los datos y rehacer el juego localmente, ejecuta en orden:

```sh
python scripts/update_stats.py
python scripts/build_breakout.py assets/calendar.json assets/eclipse/breakout.svg
python -m unittest discover -s tests
```

Los dos flujos de GitHub Actions admiten ejecución manual y actualizaciones programadas. El de estadísticas conserva en `main` las tarjetas, sus datos y Breakout. El de Snake escribe los dos SVG en la rama `output`. Revisa ambos flujos si cambia el formato del calendario de GitHub o el SVG nativo de Platane.

## Redes pendientes

El perfil permite añadir LinkedIn, X, Discord y YouTube cuando el autor confirme una URL de destino. En Discord conviene especificar si el destino es un usuario o una invitación a un servidor. Añade cada enlace al README cuando esté confirmado.

## Comprobar la presentación

Abre el perfil de GitHub en escritorio y a 390 px de ancho. Comprueba ambos temas, la portada con movimiento reducido, la lectura de las tarjetas, los dos juegos y los enlaces. En el ZIP, las cuatro capturas de la versión revisada están en la carpeta **Capturas**.
