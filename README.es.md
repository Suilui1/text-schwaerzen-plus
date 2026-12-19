# Text schwärzen Plus

**Repositorio oficial.** Este es el repositorio original de Text schwärzen Plus, de Suilui1.
La última versión es [v2.10.105 (17 de diciembre de 2026)](https://github.com/Suilui1/text-schwaerzen-plus/releases/latest).
Otras copias o forks pueden ser más antiguos.

[English](README.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · Español · [Italiano](README.it.md) · [Português](README.pt.md) · [日本語](README.ja.md) · [中文](README.zh.md)

Oculta el **texto** en imágenes, PDF y archivos de texto — en Windows, Linux, macOS y Android.
Todo ocurre en el dispositivo: sin red, sin cuenta, no se envía nada.
El nombre dice lo que hace: se oculta el *texto* de la imagen, no la imagen.

![Text schwärzen Plus](notizen/bilder/social-preview-1280x640.png)

## Descargar

| Sistema | Archivo |
|---|---|
| Windows | `Text-schwaerzen-Plus-windows-setup.exe` (instalador: menú Inicio, acceso directo, desinstalación) o `.zip` sin instalación |
| macOS | `.pkg` (instala «Text schwärzen Plus.app»), `.dmg` o `-macos-rechner.zip` |
| Linux | `.deb`, `.tar.gz` o `-linux-installer.tar.gz` (usa el Python del sistema) |
| Android | `.apk` — no está en Play Store; el dispositivo pide permiso una vez |

**Todas las versiones:** https://github.com/Suilui1/text-schwaerzen-plus/releases/latest — cada archivo se produce en una sola vía de compilación para los cuatro sistemas.

## Lo que sabe hacer

- **Dirigido automáticamente:** direcciones, teléfonos, IBAN, claves, cabeceras, saludos, nombres, códigos y números de cliente
- **Todo:** cada línea de texto reconocida
- **Selección de palabras:** las palabras reconocidas como lista con casillas; las marcadas se ocultan — en su lugar exacto en la imagen, página por página en el PDF
- **Lotes:** varios archivos en una pasada — una intensidad para todos, progreso archivo por archivo
- **Comprobar:** después de ocultar, «¿El texto ya no está?» indica si queda texto legible
- **Vista previa:** antes de ocultar, ver qué tipos tocan las reglas — números de teléfono, números fiscales e identificadores de IVA alemanes incluidos
- **Ventana inicial:** imagen, PDF y texto en tres tarjetas; «Editados recientemente» abre el archivo en la aplicación
- **Información:** dos enlaces — código fuente en GitHub y julius-k.de
- **Marcar a mano:** recuadro, resaltar, subrayar, tachar, línea, flecha, elipse, texto, sello, desenfoque — color y grosor elegibles, objetos movibles y giratorios por un tirador
- **Buscar en PDF:** encuentra una palabra en **todas** las páginas y oculta cada aparición
- **PDF buscable (opcional):** añade una capa de texto invisible, así el PDF ocultado se puede seguir buscando — sin que el texto ocultado vuelva a aparecer
- **Ver y buscar archivos de texto:** ventana propia, apariciones marcadas y contadas
- **Ocho idiomas** en la interfaz (de, en, fr, es, it, pt, ja, zh)
- **Después de guardar:** el resultado se abre junto al original — con un botón **Abrir el resultado** y un recordatorio de revisarlo

## Comparación con otras alternativas

| Criterio | Text schwärzen Plus | Vista Previa de Apple | Acrobat Pro | Editores de imagen / en línea |
|---|---|---|---|---|
| Precio y licencia | gratis, MIT | gratis (macOS) | 23,99 €/mes | casi siempre gratis |
| Detección automática | OCR y reglas: IBAN, direcciones, teléfonos, códigos | ninguna (solo a mano) | buscar y ocultar por patrones | ninguna (solo a mano) |
| PDF completos y fotos | sí, con lista de palabras para marcar | solo a mano, página por página | sí, con OCR | sin reconocimiento de texto |
| Archivos de texto (.txt) | sí, visor propio | no | no | no |
| Seguridad (PDF) | alta: las páginas pasan a ser imágenes y el texto ya no se puede copiar | alta, pero solo con la herramienta de ocultar | alta: se elimina la capa de texto | baja: el texto tapado suele seguir debajo |
| Plataformas | Windows, Linux, macOS, Android | solo macOS | Windows, macOS | según la herramienta |

Lo que hace mejor: encuentra palabras mediante OCR y las ofrece en una lista para marcar, oculta un término de búsqueda en todo un PDF y funciona en cuatro sistemas — sin suscripción, sin cuenta y sin red. Donde otros llevan ventaja: Vista Previa y Acrobat solo borran los pasajes ocultados — el resto del texto sigue siendo texto real y se puede buscar sin errores de reconocimiento. Aquí cada página pasa a ser una imagen; si se pide, la aplicación añade una capa de texto invisible a partir del reconocimiento, de modo que el PDF se puede seguir buscando, pero la capa puede contener errores de reconocimiento. Y sin una cuenta de desarrollador de Apple de pago, macOS avisa al primer inicio.

## Por qué es seguro con PDF

Pintar recuadros sobre el texto se ve bien, pero el texto sigue debajo y se puede seleccionar y copiar. Esta aplicación reescribe cada página como imagen. El resultado ya no es buscable por defecto — ese es el precio de la seguridad, y es intencionado. Si se pide, la aplicación añade una capa de texto invisible a partir del reconocimiento; el PDF se puede seguir buscando, pero el texto ocultado no vuelve a aparecer.

## Límites, dichos abiertamente

- Siempre hay que mirar el resultado: los nombres sin dirección ni número no se reconocen con seguridad.
- La versión de Android aún no tiene todas las herramientas de la de escritorio.
- Android funciona solo en dispositivos de 64 bits (arm64); los dispositivos de 32 bits ya no son compatibles.
- La versión de macOS no está firmada ni notarizada (sin cuenta de desarrollador) — clic derecho → Abrir la primera vez.
- El PDF buscable depende del reconocimiento de texto; el PDF de imagen, seguro, sigue siendo la opción predeterminada.

## Compilar y probar

```
pip install pillow pymupdf pytesseract
# más Tesseract con el archivo de idioma alemán (deu.traineddata)
```
Los paquetes de Windows y Linux incluyen Tesseract; no hay que instalar nada.
Una sola vía de compilación para los cuatro sistemas: `.github/workflows/bauen.yml`.

## Cómo se probó

Cada comprobación se nombra y falla en voz alta — ninguna solo imprime.
- Escritorio (macOS, Windows 10, Ubuntu 26.04): doce series en verde — cada botón, cada diálogo, búsqueda en PDF por todas las páginas, visor de texto con búsqueda, ocho idiomas, giro a 100/25/8/7 %, juegos de color, resultados idénticos byte a byte y píxel a píxel.
- Android: 14 pruebas instrumentadas (UIAutomator) en un Galaxy S10 (Android 16) y en un emulador — todas verdes.

## Estructura del proyecto

| Archivo | Función |
|---|---|
| `textschwaerzen/erkennung.py` | reconocimiento de texto con Tesseract, palabra por palabra con su posición |
| `textschwaerzen/regeln.py` | qué se oculta (direcciones, nombres, códigos …) |
| `textschwaerzen/masken.py` | relleno de los recuadros |
| `textschwaerzen/pdf.py` | rasterización de páginas PDF y su reescritura |
| `textschwaerzen/gui.py` | ventanas: selección, lista de palabras, recuadro, progreso, vista de texto |
| `textschwaerzen/editor.py` | editor de marcas: herramientas, zoom, giro, búsqueda |
| `textschwaerzen/markieren.py` | las marcas y cómo pasan a la imagen |
| `textschwaerzen/textdatei.py` | ocultar archivos de texto línea por línea |
| `android/` | versión de Android (Kotlin) |
| `.github/workflows/bauen.yml` | la única vía de compilación para los cuatro sistemas |

## Línea de comandos (para comprobar)

```
python -m textschwaerzen --bild photo.png --modus gezielt
python -m textschwaerzen --pdf contract.pdf --modus alles
python -m textschwaerzen --text minutes.txt --modus alles
```

El resultado aparece junto al original y se llama `<name>-bearbeitet.<ext>`
(interfaz alemana; interfaz inglesa: `<name>-edited.<ext>`).

## Código y licencia

Código: https://github.com/Suilui1/text-schwaerzen-plus · Licencia: véase [LICENSE](LICENSE) · Comentarios: [issues](https://github.com/Suilui1/text-schwaerzen-plus/issues)

## Android con Obtainium

La versión de Android se adjunta a cada publicación como **APK**. Si no quieres pasar por
Google, usa [Obtainium](https://github.com/ImranR98/Obtainium): una aplicación gratuita que lee
las publicaciones de GitHub y mantiene la aplicación actualizada desde allí.

1. Instala **Obtainium** una vez (el APK de sus propias versiones).
2. Toca **+** en Obtainium y pega esta dirección:
   `https://github.com/Suilui1/text-schwaerzen-plus`
3. Toca **Añadir**, instala la versión que encuentre — listo.

A partir de entonces Obtainium avisa de cada nueva versión, la descarga y la instala. La
aplicación está firmada con una clave estable, así que actualizar funciona sin desinstalar.

**Nota:** si el dispositivo aún tiene una versión de prueba muy antigua firmada con otra clave,
hay que quitarla **una vez**. Obtainium lo dirá al instalar.
