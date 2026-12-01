# odoo-pos-cajas

Módulo personalizado para el **Punto de Venta (TPV) de Odoo 20**: `pos_cajas_custom`.

## Funcionalidades

1. **Selector de categorías paginado**: se elimina la barra de desplazamiento (scroll) del
   selector de categorías y se muestran por páginas. En la esquina inferior derecha aparecen
   los botones **«Anterior»** y **«Siguiente»** (desde la última página, «Siguiente» vuelve a la
   primera) y un indicador «Página X / N». El número de categorías por página es configurable
   (0 = sin paginar). Al pulsar una categoría con subcategorías, salta automáticamente a la
   página donde aparecen sus subcategorías.
2. **Tamaño de botones configurable** para categorías y para productos: Pequeño, Normal
   (estándar de Odoo), Grande, Muy grande o Personalizado (ancho y alto en píxeles).
3. **Fuentes personalizables** (familia y tamaño en px) por separado para categorías y para
   artículos. Incluye fuentes habituales (Arial, Verdana, Roboto, Georgia...) o una familia CSS
   personalizada.
4. **Ordenación** de categorías y de productos:
   - **Alfabético** (por defecto).
   - **Por secuencia**: orden manual con números (1, 2, 3...). A igual secuencia, por nombre.
   - Se reutilizan los campos estándar de Odoo: `sequence` en *Categoría de TPV* y
     `pos_sequence` («Secuencia TPV») en el producto, que ahora se muestran en sus formularios.
   - Los productos favoritos se siguen mostrando primero, como en Odoo estándar.

## Estructura

```
pos_cajas_custom/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── pos_config.py            # Campos de configuración por TPV + carga en el TPV
│   ├── pos_category.py          # Asegura la carga de `sequence` en el TPV
│   ├── product_template.py      # Asegura la carga de `pos_sequence` en el TPV
│   └── res_config_settings.py   # Campos related para Ajustes > Punto de venta
├── views/
│   ├── pos_config_views.xml           # Pestaña «Diseño TPV Cajas» en la ficha del TPV
│   ├── res_config_settings_views.xml  # Bloque «Diseño TPV Cajas» en Ajustes
│   ├── pos_category_views.xml         # Campo Secuencia en el formulario de categoría
│   └── product_template_views.xml     # Campo Secuencia TPV en el producto
└── static/src/app/
    ├── utils/cajas_utils.js                         # Ordenación y variables CSS
    ├── components/category_selector/*.js|xml|scss   # Parche de CategorySelector (paginación)
    ├── screens/product_screen/*.js|xml|scss         # Parche de ProductScreen (tamaños/fuentes)
    └── services/pos_store.js                        # Parche de PosStore (orden de productos)
```

## Instalación

1. Clona este repositorio en el servidor y añade la carpeta del repositorio al `addons_path`
   de Odoo (la carpeta `pos_cajas_custom` es el módulo):
   ```bash
   git clone git@github.com:LogiTecno/odoo-pos-cajas.git /opt/odoo/custom/odoo-pos-cajas
   # odoo.conf -> addons_path = ...,/opt/odoo/custom/odoo-pos-cajas
   ```
2. Reinicia Odoo.
3. Activa el modo desarrollador, ve a **Aplicaciones → Actualizar lista de aplicaciones**,
   busca «TPV Cajas» e instala el módulo.
   (Por línea de comandos: `odoo -d <base_de_datos> -i pos_cajas_custom`.)
4. Para actualizar tras cambios: `odoo -d <base_de_datos> -u pos_cajas_custom`.

## Uso

1. **Punto de venta → Configuración → Ajustes**, elige el TPV en la cabecera y configura el
   bloque **«Diseño TPV Cajas»** (también disponible en la pestaña «Diseño TPV Cajas» de la ficha
   de cada TPV):
   - Categorías por página.
   - Orden de categorías y de productos (Alfabético / Por secuencia).
   - Tamaño de botones de categoría y de producto (y ancho/alto si es Personalizado).
   - Fuente y tamaño de letra de categorías y de artículos (0 = tamaño por defecto).
2. Para el orden manual:
   - Categorías: **Punto de venta → Configuración → Categorías de TPV**, campo **Secuencia**
     (o arrastrando el asa en la lista).
   - Productos: pestaña **Punto de venta** del producto, campo **Secuencia TPV** (o arrastrando
     el asa en la lista de productos del TPV).
3. Guarda y **cierra y vuelve a abrir la sesión del TPV** (o recarga la página del TPV) para que
   se carguen los nuevos ajustes.

## Notas técnicas

- Compatible con Odoo 20 (rama `20.0`): parchea `CategorySelector`
  (`@point_of_sale/app/components/category_selector/category_selector`),
  `ProductScreen` (`@point_of_sale/app/screens/product_screen/product_screen`) y `PosStore`
  (`@point_of_sale/app/services/pos_store`) con `patch` de `@web/core/utils/patch`, y hereda los
  templates `point_of_sale.CategorySelector` y `point_of_sale.ProductScreen` con
  `t-inherit-mode="extension"`.
- Los estilos se aplican mediante variables CSS (`--cajas-cat-w`, `--cajas-cat-h`,
  `--cajas-cat-font`, `--cajas-prod-w`, ...) definidas en la raíz de la pantalla de productos.
- Con la opción «Agrupar productos por categorías» activa, el orden de los *grupos* sigue siendo
  el de Odoo (secuencia de categoría); el orden de los productos dentro de cada grupo sí respeta
  el ajuste del módulo.

Licencia: LGPL-3.
