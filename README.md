# JPM Recambios — demo estática

Landing responsive construida a partir de los manifiestos verificados de la campaña. El contenido funciona sin JavaScript; `script.js` añade únicamente mejoras de interacción al menú móvil.

## Archivos

- `index.html`: contenido y estructura semántica.
- `styles.css`: diseño responsive y estados de foco.
- `script.js`: cierre accesible del menú móvil.
- `assets/`: activos first-party aprobados, sin modificaciones.
- `image-sources.json`: procedencia, integridad y estado de uso de los activos.
- `manifest.snapshot.json`: hechos y restricciones usados en la construcción.
- `tests/test_site.py`: pruebas de contenido, integridad, accesibilidad básica y guardrails.

## Uso local

No requiere dependencias ni proceso de compilación. Puede abrirse `index.html` directamente o servirse desde esta carpeta:

```bash
python3 -m http.server 8000
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Límites editoriales

La demo no publica precios, disponibilidad, testimonios ni afirmaciones no verificadas. No presenta marcas como clientes y no usa vídeo ni medios generados por IA.
