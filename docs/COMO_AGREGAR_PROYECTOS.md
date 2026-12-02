# Mantener el perfil de Leon D. Anny

El contenido principal vive en `README.md`. El alias de presentación es Leon D. Anny; la cuenta y todas las URLs siguen siendo `DansLeon2`.

## Añadir una misión

1. Comprueba que el repositorio existe, es público y contiene el código de las funciones que vas a describir.
2. Añade un bloque de Markdown dentro de `active-quests/`: título enlazado, un párrafo breve y una línea `<samp>` con las tecnologías realmente utilizadas.
3. Mantén dos o tres proyectos visibles. Prioriza el trabajo sustancial y evita repetir variantes del mismo proyecto.
4. Distingue `Planned`, prototipo y funcionalidad implementada. Una idea sin repositorio no lleva un enlace inventado.
5. Revisa el perfil publicado a 390 px y en escritorio, en claro y oscuro.

StayBill es una propuesta futura de base reutilizable de facturación. Cuando se publique ese nuevo proyecto, comprueba su URL y sustituye la nota `Planned` por una descripción basada en su código. Los repositorios históricos con nombres parecidos no son automáticamente esa nueva propuesta.

Nunca publiques enlaces, nombres, capturas o código de proyectos privados sin una autorización específica. No cambies la visibilidad de otros repositorios como parte de este mantenimiento.

## Tecnologías

Los badges locales están en `assets/inventory/`. Añade tecnologías solo cuando existan dependencias o código que las respalden. Conserva el mismo tamaño y la paleta monocromática; el badge debe enlazar a un proyecto público pertinente. Los intereses en hardware no equivalen a experiencia demostrada con una placa concreta.

## Regenerar el pixel art

Desde la raíz del repositorio:

```powershell
python -m pip install -r requirements-art.txt
python scripts/make_pixel_assets.py
python scripts/build_terminal.py
```

El generador dibuja escenas originales a baja resolución, escala con vecino más próximo y cuantiza a seis colores. No usa modelos generativos. El código funciona en Windows y Linux y no depende de fuentes instaladas en una ruta específica.

Se generan hero, divisor opcional y footer. El divisor puede usarse una vez; el README actual prioriza solo hero y footer para reducir distracciones. La demostración de serpiente del paquete original queda fuera del repositorio y no se genera con este script.

El terminal tiene dos SVG editables y un generador: `06_terminal_profile.svg` y `06_terminal_profile_mobile.svg`. El elemento `picture` elige la variante móvil hasta 600 px. Revisa ambas al modificar campos para evitar texto pequeño o cortado.

## Estadísticas y contribuciones

- `Profile Statistics - Monochrome` actualiza diariamente los SVG y `assets/stats.json`. Usa la API pública, excluye forks y repositorios privados y conserva el último resultado si la consulta falla. Los porcentajes son bytes de GitHub Linguist, no tiempo ni nivel de dominio.
- `Contribution Snake - Monochrome` conserva Platane/snk, su programación diaria y el token automático de Actions. El postprocesador `scripts/style_snake.py` añade contraste, una cabeza blanca con ojo y cola plata sin modificar fechas, celdas de contribución ni la trayectoria calculada.
- La versión principal se sirve desde `output/github-snake.svg`. `output/github-snake-platane.svg` conserva la salida nativa de Platane como fallback. Si el postprocesador falla, la publicación continúa con el SVG nativo generado en esa ejecución.
- El token de cada workflow limita la escritura a contenidos de este repositorio. No hace falta añadir un PAT ni otro workflow de serpiente.

Antes de publicar, valida enlaces, carga y reproducción de imágenes; revisa las dos ejecuciones en Actions. Los GIFs pueden mostrar controles de reproducción por una preferencia del visitante de GitHub. La cuadrícula nativa de GitHub conserva su propio diseño; la serpiente vive en el README.

## Publicar cambios

Comprueba `git status`, sincroniza `main`, crea una rama y realiza commits de cambios reales. Publica sin forzar el historial. Conserva los recursos antiguos mientras haya enlaces que puedan depender de ellos.
