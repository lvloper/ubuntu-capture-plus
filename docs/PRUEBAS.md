# Pruebas de Captura +

## Idiomas en 0.2.1

Ejecutá `LANGUAGE=en ./tests/run.sh` y `LANGUAGE=es ./tests/run.sh` para comprobar los dos idiomas. Las pruebas de integración admiten `CAPTURA_TEST_LANGUAGE=es tests/gnome/run.sh photo` y `CAPTURA_TEST_LANGUAGE=es tests/gnome/run.sh av`. Sin esa variable se prueban en inglés. La activación comprueba ambos idiomas.

## Cobertura de la versión 0.2.0

El código se probó en amd64. Para 22.04, 24.04, 26.04 y 26.10 se utilizaron máquinas virtuales con Ubuntu Base y paquetes de los repositorios oficiales. En 25.04 se usó el GNOME del equipo de desarrollo en una sesión aislada. Las pruebas de integración usan Wayland, un monitor virtual y audio sintético. No requieren abrir ni grabar el escritorio real.

| Ubuntu | GNOME Shell | Python | Paquete y editor | Integración |
| --- | --- | --- | --- | --- |
| 22.04 LTS | Sin Shell en la prueba | 3.10 | Instalación y editor con Xvfb | No se admite la extensión en GNOME 42 |
| 24.04 LTS | 46 | 3.12 | APT y Xvfb | Foto, portal, video, audio y activación |
| 25.04 | 48 | 3.13 | Construcción y editor desde el código | Foto, portal, video y audio |
| 26.04 LTS | 50 | 3.14 | APT y Xvfb | Foto, portal, video, audio y activación |
| 26.10 | 51 | 3.14 | APT y Xvfb | Foto, portal, video, audio y activación |

GNOME 47 y 49 figuran en los metadatos por compatibilidad con la misma interfaz. No se verificaron con una sesión completa. X11, otras arquitecturas y los servicios de captura de otros escritorios necesitan pruebas propias. Las versiones intermedias antiguas de Ubuntu no forman parte de la matriz de CI.

## Pruebas rápidas

Seguí los [pasos de preparación](../CONTRIBUTING.md#preparar-el-entorno-en-ubuntu) y ejecutá estos comandos desde la raíz.

```sh
./tests/run.sh
./tests/package.sh
```

La primera prueba usa Xvfb y un directorio de usuario temporal. Cubre las herramientas, los controles, el guardado sin sobrescritura, los permisos de GNOME, la migración, las respuestas del portal y el procesamiento de medios sintéticos. La segunda genera dos paquetes, compara los bytes, revisa la estructura, comprueba la suma y valida los metadatos de escritorio.

## Pruebas de GNOME

En una máquina de pruebas con GNOME Shell compatible, instalá las herramientas adicionales.

```sh
sudo apt install gnome-shell gjs gnome-session-bin xdg-desktop-portal-gnome \
  dbus-daemon python3-pil pipewire pipewire-pulse wireplumber \
  gstreamer1.0-pipewire gstreamer1.0-plugins-good libgl1-mesa-dri
```

Usá una terminal de usuario normal. Cada prueba crea un directorio temporal, imprime la ruta e inicia un compositor y un bus de sesión independientes. Allí quedan las capturas sintéticas y los registros para inspección.

```sh
tests/gnome/run.sh photo
tests/gnome/run.sh portal
tests/gnome/run.sh av
tests/gnome/run.sh av-failure
```

- **Foto.** Presiona Impr Pant con un teclado virtual, alterna el lápiz y el cursor, compara sus estilos y comprueba la separación de 8 píxeles. Dibuja con el puntero, presiona Enter y verifica los píxeles pegados en otra ventana.
- **Portal.** Cancela una solicitud con Esc y confirma otra. Verifica que se abra un solo editor.
- **Video.** Genera una salida de 440 Hz y una entrada de 880 Hz en un servidor privado. Recorre los cuatro modos y verifica los cuadros en movimiento, las frecuencias esperadas, el original y el aviso de guardado. La variante `av-failure` desconecta el servicio de audio y comprueba que se avise sobre el problema y se guarde el video original.

Para probar los archivos instalados en una máquina descartable que ya tiene el paquete, ejecutá

```sh
export CAPTURA_TEST_INSTALLED=1
./tests/run.sh
tests/gnome/run.sh activation
tests/gnome/run.sh photo
tests/gnome/run.sh portal
tests/gnome/run.sh av
tests/gnome/run.sh av-failure
```

La prueba de activación habilita la extensión en el perfil temporal, inicia otra sesión con el mismo perfil y prueba desactivarla y volverla a activar. Comprueba que otras preferencias de extensiones sigan intactas.
