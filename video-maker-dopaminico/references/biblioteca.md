# Biblioteca de b-roll, música y sonidos

El skill no incluye videos de stock, música ni sonidos grabados. Los efectos de sonido que trae son sintetizados por código. Todo lo demás lo aporta el usuario o se descarga con su permiso.

## Dónde va

El modo dopamina busca la biblioteca en este orden:
1. La ruta de la variable de entorno `LIB`.
2. `biblioteca/` dentro de la carpeta del video.
3. `biblioteca/` dentro del skill (útil para una biblioteca compartida entre videos; está en `.gitignore`).

Estructura sugerida:

```
biblioteca/
  video/broll/          clips de apoyo (se recortan a 9:16 solos)
  video/overlays_luz/   destellos y quemados sobre fondo negro, se mezclan en modo screen
  video/particulas/     brillos sobre fondo negro
  musica/
  CATALOGO.md           una fila por archivo: nombre, origen, licencia, en qué video se usó
```

- `K.bgv("video/broll/clip.mp4", segundo_inicial, t0, t1, focus=0.45)` pone un clip detrás de la persona. Acepta también rutas absolutas.
- Música: `MUS=biblioteca/musica/tema.mp3 python3 $KIT/dopamina/master.py ...`.
- Sonidos propios: archivos `.wav` mono a 48 kHz en `sfx_lib/` dentro de la carpeta del video. Se usan por su nombre de archivo: `fx(t, "mi_sonido")`.
- Fotos de apoyo: `.jpg` en `fotos/` dentro de la carpeta del video (`fx.photo`, `fx.back_img`, `fx.circle_img` en dopamina; `foto(ruta, t0, t1)` en motion).

## Reglas para descargar

- Pide permiso al usuario antes de descargar cualquier archivo, indicando nombre, origen y tamaño.
- Antes de usar un archivo, abre la página de licencia del sitio de origen y confirma que cubre el uso previsto (anuncios pagados, redes, clientes). Las licencias cambian y dentro de un mismo sitio la de video puede ser distinta de la de música o sonidos. No des por buena una licencia de memoria.
- Anota cada archivo en `CATALOGO.md` con su origen y la licencia leída ese día.
- No uses sitios sin licencia clara.
- No uses a personas identificables de forma que parezca que respaldan la marca.

## Reglas de uso

- Pocas imágenes y precisas: de 3 a 5 en 70 s, solo donde ilustran algo concreto que se está diciendo.
- La imagen coincide exactamente con lo dicho. Si no hay clip que coincida, se hace una tarjeta o un gráfico.
- Sin clips de gente posando (apretones de manos, sonrisas a cámara).
- No repetir imágenes entre videos de la misma marca. El catálogo sirve para saber qué ya se usó.
- Música tranquila y sin golpes fuertes bajo la voz: unos 15 dB por debajo y 6 dB menos mientras se habla (valores por defecto de `master.py`).
- Los sonidos grabados de bancos (whoosh, monedas, latidos) suelen sentirse caricaturescos. Los sintetizados del skill son más discretos; empieza por esos.
