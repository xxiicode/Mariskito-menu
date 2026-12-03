# Mariskito · Carta digital

Código de la carta digital de Mariskito, Puerto Madryn. El sitio es estático y no requiere servidor ni dependencias JavaScript. Abrí `dist/index.html` o serví `dist/` por HTTP para previsualizarlo.

La planilla maestra se mantiene privada y no está en este repositorio. Para actualizar la carta, exportá la pestaña Registro a XLSX o pasá sus filas A:H como un array JSON y ejecutá `python tools/build_menu.py <exportación>` (XLSX requiere `openpyxl`). Verificá el resultado antes de publicarlo. El generador incluye solo datos confirmados para la carta pública.

La publicación actual está en ChatGPT Sites; este repositorio privado no modifica por sí solo esa versión.
