# Seguridad

## Informar una vulnerabilidad

Usá [Report a vulnerability en GitHub](https://github.com/lvloper/ubuntu-capture-plus/security/advisories/new) para enviar un informe privado al equipo del proyecto. Si la opción no aparece, pedí que se habilite el canal privado sin publicar los detalles del problema.

Indicá la versión de Captura +, Ubuntu, GNOME y el tipo de sesión. Describí el impacto y los pasos mínimos para reproducirlo con una imagen o audio sintético. No incluyas capturas reales, grabaciones privadas, contraseñas, tokens ni registros sin revisar. Evitá informar vulnerabilidades mediante issues o pull requests públicos.

Las correcciones se preparan para la última versión estable de Captura +. Si encontraste un problema en una versión anterior, indicá si también ocurre con la más reciente.

## Datos locales y permisos

- La extensión se ejecuta dentro de GNOME Shell. La activación y la desactivación se aplican a tu usuario. Las capturas y los videos se procesan en la computadora. La aplicación no incluye telemetría ni una función de subida.
- GNOME conserva el original. El editor copia la imagen a pedido o guarda una copia nueva. Un gestor de portapapeles puede conservar imágenes copiadas.
- El botón **Tapar** cubre píxeles en el resultado editado. El original puede contener información visible. Antes de compartir un archivo comprobá qué versión elegiste.
- La grabación de audio es opcional. Se inicia con la grabación de pantalla si elegiste una fuente. La aplicación guarda pistas temporales en un directorio privado hasta terminar la mezcla. Una interrupción brusca de la sesión podría dejar archivos temporales.
- Los avisos de guardado pueden mostrar el nombre o la ruta de un archivo. Revisá qué se ve en pantalla antes de compartirla.
- Instalá con APT y ejecutá la interfaz y los comandos de configuración como usuario normal.
