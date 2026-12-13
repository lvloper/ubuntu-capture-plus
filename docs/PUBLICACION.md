# Publicar una versión

Esta guía es para quienes mantienen el proyecto. No hace falta seguirla para instalar Captura +.

## Antes de abrir el repositorio

1. Confirmá que tenés derecho a distribuir el código, los iconos y las imágenes. Revisá las licencias del proyecto y de la ficha AppStream. Usá ejemplos sintéticos.
2. Revisá el árbol, los commits, las ramas y las etiquetas. Si alguna vez hubo secretos o datos privados, conservá el historial anterior en privado y partí de un repositorio nuevo con archivos revisados. Revocá cualquier credencial expuesta.
3. Revisá también incidencias, solicitudes de cambios, wiki, artefactos, publicaciones anteriores y registros de Actions si el repositorio de destino ya existe.
4. Comprobá el nombre y la cuenta de publicación. En caso de cambiar de ubicación, buscá `lvloper` en la documentación, las plantillas y los metadatos de Debian, GNOME y AppStream. Revisá el contacto del paquete. Mantené el identificador `captura@leveloper.ar` para no romper actualizaciones.
5. Validá la construcción desde un clon nuevo. Corré las [pruebas](PRUEBAS.md) y comprobá el resultado de las revisiones con Gitleaks, actionlint y zizmor.

```sh
gitleaks dir --redact --no-banner .
gitleaks git --redact --no-banner .
actionlint
zizmor --offline --persona auditor .github/workflows
```

## Configurar GitHub

- Creá un repositorio sin archivos iniciales con `main` como rama predeterminada. Publicá solo el historial revisado. Subí primero la rama para verificar CI antes de enviar etiquetas.
- Habilitá los informes privados de vulnerabilidades y verificá que el enlace de SECURITY.md funcione. Activá el análisis de secretos y la protección de envíos en cuanto estén disponibles.
- Protegé `main` contra borrado y envíos forzados. Exigí solicitudes de cambios y los controles `Code and package`, `Ubuntu 22.04`, `Ubuntu 24.04`, `Ubuntu 26.04` y `Ubuntu 26.10` una vez registrados.
- Restringí la creación y modificación de etiquetas `v*` a mantenedores de confianza. Solo el trabajo de publicación necesita permiso para escribir en el repositorio.
- Revisá Dependabot y las versiones de las imágenes de Ubuntu fijadas en el flujo de CI. Actualizá la matriz al cambiar el ciclo de soporte.

## Preparar una entrega

Usá versiones semánticas `X.Y.Z`. Actualizá `VERSION`, `CHANGELOG.md`, los nombres de paquete de la documentación y la fecha de los metadatos y del manual. Para cambios en la extensión, aumentá también el entero `version` en `extension/metadata.json`.

Una vez que CI pase en el commit de entrega y se autorice la publicación, el mantenedor puede enviar la etiqueta. Si la etiqueta exacta ya existe localmente, verificá que apunte al commit correcto antes de enviarla.

```sh
tag="v$(cat VERSION)"
git show-ref --verify --quiet "refs/tags/$tag" || git tag -a "$tag" -m "Captura + $tag"
test "$(git rev-parse "$tag^{commit}")" = "$(git rev-parse HEAD)" && git push origin "refs/tags/$tag"
```

La etiqueta inicia las pruebas. El trabajo de publicación compara el nombre de la etiqueta con `VERSION`, construye el paquete y adjunta el `.deb` y `SHA256SUMS` a GitHub Releases con el token temporal del trabajo. Las solicitudes de cambios no tienen permisos de publicación.

Verificá la descarga, su suma SHA-256 y la instalación desde un entorno limpio. Si una versión publicada requiere una corrección, prepará una nueva versión.
