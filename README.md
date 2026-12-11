# Salud mental en México

Nota parlamentaria digital sobre salud mental, condiciones de vida y protección jurídica. Corte documental: 11 de diciembre de 2026.

## Leer la nota

Abra `index.html` en el navegador. El archivo es autónomo y funciona sin instalar dependencias. Los gráficos permiten consultar tasas por entidad, indicadores regionales y una serie histórica. Cada cifra incluye fuente y periodo de referencia.

## Material editorial y datos

- `data/indicadores.csv` contiene las observaciones con territorio, población, unidad, fuente e intervalos de confianza cuando se transcribieron.
- `data/presupuesto.csv` presenta los renglones aprobados del PEF dentro de cada anexo. No deben sumarse para construir un total nacional.
- `data/fuentes.csv` contiene las referencias, ligas y localizadores.
- `data/glosario.json` reúne las orientaciones internacionales y su lectura legislativa para México.
- `src/articulo.html` contiene el texto editorial. `src/estilo.css` y `src/lector.js` controlan la presentación y las consultas.

Para regenerar la publicación después de modificar el texto o los datos, ejecute `python3 build.py` desde la raíz. El resultado es un HTML estático compatible con GitHub Pages. Las recomendaciones técnicas y las experiencias extranjeras se distinguen de los derechos vigentes en México.
