# Ficha de marca

Cada marca es una carpeta en `marcas/<marca>/` con un `marca.py`, sus fuentes y sus PNG. Se elige con `MARCA="<marca>"` en `conf.py` o con la variable de entorno `MARCA`. Los campos que falten toman el valor por defecto de `comun/marca.py`.

Las fuentes se buscan primero en la carpeta de la marca y después en `fuentes/` del skill, donde viene Montserrat (Black, ExtraBold, Bold, SemiBold y dos cursivas).

## Campos

| Campo | Qué es | Dónde se usa |
|---|---|---|
| `nombre` | Nombre como aparece en pantalla, en mayúsculas | Tercio inferior (motion), tarjetas de perfil y de datos (dopamina) |
| `nombre_corto` | Nombre de pila o forma corta | Frases como "Tú y ..." en la tarjeta de videollamada |
| `rol` | Rol o eslogan | Bajo el nombre |
| `usuario` | Cuenta de redes, con arroba | Bajo el logo final. Vacío para no mostrarlo |
| `acento` | Color principal (R, G, B) | Títulos, gráficos, íconos, checks, palabra activa de los subtítulos, botón |
| `claro`, `gris` | Colores de texto sobre video | Texto principal y secundario |
| `oscuro` | Fondo de los cierres | Pantalla final y logo animado |
| `fuente_titulo` | Fuente de títulos del modo motion, se usa en mayúsculas | `top()`, `titulo()`, cifras |
| `titulo_trazo` | Engrosado en px para fuentes finas. 0 si ya es gruesa | Títulos del modo motion |
| `fuente_apoyo`, `peso_apoyo` | Fuente de la línea de apoyo o palabra clave; el peso solo aplica a fuentes variables | `titulo()` en motion, `font("Serif", n)` en dopamina |
| `fuente_texto` | Fuente de listas, etiquetas y subtítulos del modo motion | Mejor una fuente variable con eje de peso |
| `fuente_ui` | Familia sans del modo dopamina | Tarjetas, titulares y subtítulos. Busca `<familia>-Black`, `-Bold`, `-Medium`, `-Regular` en `.otf` o `.ttf`; si un peso falta usa el más cercano |
| `cta_1`, `cta_2`, `cta_3` | Tres líneas de la pantalla final de anuncio | `CIERRE="cta"`. La segunda va grande y en acento |
| `boton` | Texto del botón animado | `K.button()` |
| `isotipo` | Símbolo solo, PNG transparente | Tercio inferior, tarjetas |
| `logo` | Logo apilado para fondo oscuro, PNG transparente: símbolo arriba y líneas de texto debajo, separados por franjas vacías | Cierre con logo animado |
| `portada_color`, `portada_fuente`, `portada_estrechar` | Color, fuente y estrechamiento horizontal del texto de portada | `scripts/portada.py` |

## Crear una marca

```
python3 scripts/nueva_marca.py acme --nombre "Acme Estudio" --rol "Diseño de interiores" --usuario @acme \
    --acento "#2EC4B6" --isotipo ~/acme/iso.png --logo ~/acme/logo_apilado.png \
    --fuente-titulo ~/acme/Titulo.ttf --fuente-texto ~/acme/Texto.ttf --fuente-apoyo ~/acme/Cursiva.ttf \
    --cta "Toca el|BOTÓN DE ABAJO|y pide tu cotización" --boton "Pedir cotización"
```

- Sin `--isotipo` ni `--logo` se generan provisionales con la inicial y el nombre. Sirven para trabajar; hay que avisarlo y cambiarlos por los reales.
- `--forzar` reescribe una marca que ya existe.
- Después se puede editar `marca.py` a mano.

## Comprobaciones

- Las fuentes tienen tildes, ñ, signos de apertura, cifras y símbolos de moneda. Una fuente sin esos glifos dibuja cuadros vacíos.
- El color de acento se lee sobre video oscuro y sobre tarjetas blancas. Un acento muy claro pierde contraste en las tarjetas.
- `python3 motion/render.py logo` (dentro de una carpeta con `conf.py`) deja `logo_seq.jpg` con seis momentos del cierre con logo. Si el logo sale partido en un orden raro, revisa que el PNG tenga el símbolo arriba y franjas transparentes entre líneas.
- Una fuente de pago o con licencia restringida no se sube a un repositorio público junto con la marca.
