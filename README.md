# ¿Cómo se siente México?

[Leer la presentación interactiva](https://adelasantos12.github.io/nota-parlamentaria_salud-mental/). Nota parlamentaria con corte documental al 11 de diciembre de 2026.

Elaboró **Adela B. Santos Domínguez**, Investigadora A. Supervisó **Martín García Osorio**, director de Estudios de Constitucionalidad. Producto elaborado para el Centro de Estudios de Derecho e Investigaciones Parlamentarias (CEDIP).

La lectura comienza con la satisfacción con la vida y explora síntomas, atención, mortalidad y condiciones de vida. Las siguientes escenas comparan países, presentan orientaciones de la OMS y la OPS y explican derechos, servicios y partidas del PEF 2027.

El botón **Presentar** muestra una escena a la vez. Las flechas del teclado permiten avanzar o retroceder y Escape devuelve a la lectura continua. Las gráficas muestran fuentes y poblaciones de referencia. La ilustración de portada es editorial. En la gráfica de cien, cada figura representa aproximadamente un punto porcentual.

## Editar y reproducir

Las bases y el catálogo de referencias están en `data/`. Los CSV distinguen año, población, territorio y unidad. El glosario completo se conserva en `data/glosario.json`. Los anexos transversales del PEF pueden contener partidas coincidentes.

El texto está en `src/articulo.html`, los estilos en `src/estilo.css`, las interacciones en `src/lector.js` y las figuras originales en `src/figuras.py`. Al ejecutar `python3 build.py` se genera `index.html`. El archivo contiene las gráficas y funciona sin conexión. Los enlaces a las fuentes requieren acceso a internet.

La rama editorial es `main`. GitHub Pages sirve el mismo contenido desde `gh-pages`.

Los montos aprobados se transcriben en pesos en `data/presupuesto.csv`. El subtotal del E032 usa exclusivamente las cuatro acciones del anexo 19 (ramo 12). En `data/comparacion_institucional.csv` se conserva por separado la estimación del CIEP para dos instituciones, con etapa y unidad por registro.
