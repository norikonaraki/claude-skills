# Ficha de marca

Cada marca es una carpeta en `marcas/<marca>/` con un `marca.py`, sus fuentes y sus PNG. Se elige con `MARCA="<marca>"` en `conf.py`. Los campos que falten toman el valor por defecto de `comun/marca.py`. Las fuentes se buscan primero en la carpeta de la marca y después en `fuentes/` del skill, donde viene Montserrat.

## Campos que usa este skill

| Campo | Qué es | Dónde se ve |
|---|---|---|
| `acento` | Color principal (R, G, B) | Palabra clave en cursiva (`"k"`, `"kf"`) |
| `claro` | Color del texto principal | Líneas gruesas, pequeñas y subtítulos mínimos |
| `fuente_ui` | Familia sans: busca `<familia>-Black`, `-Bold`, `-Medium` en `.otf` o `.ttf` | Líneas `"b"`, `"s"`, `"xs"` y subtítulos mínimos |
| `fuente_apoyo` | Cursiva con serifa de la marca. Mejor una fuente variable con eje de peso | Palabra clave |
| `oscuro` | Fondo de los cierres | Cierre con logo o con llamado a la acción |
| `logo`, `usuario` | Logo apilado para fondo oscuro (PNG transparente) y cuenta de redes | `CIERRE="logo"` |
| `cta_1`, `cta_2`, `cta_3` | Tres líneas del llamado a la acción | `CIERRE="cta"` |
| `nombre`, `rol`, `isotipo` | Datos generales de la marca | No se muestran en los titulares |

La combinación que define el look es `fuente_ui` (una sans gruesa y limpia) con `fuente_apoyo` (una cursiva con serifa de buen peso). Una cursiva muy fina se pierde sobre el video.

## Crear una marca

```
python3 scripts/nueva_marca.py acme --nombre "Acme Estudio" --rol "Diseño de interiores" --usuario @acme \
    --acento "#2EC4B6" --isotipo ~/acme/iso.png --logo ~/acme/logo_apilado.png \
    --fuente-apoyo ~/acme/Cursiva-Italic.ttf --fuente-ui Satoshi
```

- Sin `--isotipo` ni `--logo` se generan provisionales con la inicial y el nombre. Sirven para trabajar; hay que avisarlo y cambiarlos por los reales.
- `--forzar` reescribe una marca que ya existe.
- Después se puede editar `marca.py` a mano.

## Comprobaciones

- Las fuentes tienen tildes, ñ, signos de apertura, cifras y símbolos de moneda. Una fuente sin esos glifos dibuja cuadros vacíos.
- El color de acento se lee sobre video oscuro y sobre tarjetas blancas. Un acento muy claro pierde contraste en las tarjetas.
- Una fuente de pago o con licencia restringida no se sube a un repositorio público junto con la marca.
