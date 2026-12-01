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

## Plantilla RetailForce (VERI*FACTU)

Basada en el artículo de RetailForce «VERI*FACTU: requisitos del documento en España»
(<https://support.retailforce.cloud/hc/es/articles/34684470819729>), contrastado con la Orden HAC/1177/2024
(arts. 20 y 21) y el documento de la AEAT «Detalle de las especificaciones técnicas del código QR de la factura».

- **«QR tributario:»** centrado encima del QR, con 48 px de separación (6 mm o más, el valor recomendado;
  el mínimo es 2 mm). Texto y leyenda en `text-large` (30 px), el tamaño mayor de los datos del ticket.
- **QR** de 248 × 248 px, nivel de corrección M: 38,75 mm con la convención 512 px = 80 mm y 31 mm en
  una impresora de 203 ppp (8 puntos/mm); dentro de 30-40 mm en ambos casos. Espacio en blanco ≥ 6 mm
  alrededor. Comprueba con una regla en tu impresora: si imprime a otra resolución, ajusta el ancho.
- **«VERI*FACTU»** justo debajo del QR, centrado. El bloque va al principio del ticket (AEAT, apartado 3).
- **Origen del QR**: el módulo estándar `l10n_es_edi_verifactu_pos` calcula `pos.order.l10n_es_edi_verifactu_qr_code`
  cuando el pedido se ha registrado en la AEAT. Ese campo es una ruta `/report/barcode/?…&value=<URL AEAT>`;
  este módulo extrae la URL de cotejo (`…/ValidarQR?nif=…&numserie=…&fecha=…&importe=…`) y genera el QR con
  nivel M como imagen base64: `image['ptd_vf_qr']` (también `extra_data['ptd_vf_url']`). En el TPV se hace
  en JS (`generateQRCodeDataUrl`), sin llamar al servidor. Si no hay dato (módulo no instalado o pedido
  aún sin registrar) no se imprime el bloque del QR ni la leyenda, y no queda hueco. El módulo no
  fabrica nunca una URL propia: el QR solo debe imprimirse si el registro existe en la AEAT.
- **Serie y número**: `extra_data['ptd_doc_series']` y `extra_data['ptd_doc_seq']`, separados por la última «/».
  Con VERI*FACTU se usa el número que Odoo registra en la AEAT (`numserie` del QR, o el de la factura, o
  `<id del TPV>/<secuencia de 6 cifras>` en simplificadas); sin VERI*FACTU, el nº de documento habitual.
- **Desglose de IVA**: una fila por tipo (`extra_data['prices']['taxes']`) con base imponible y cuota, y total.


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

---

# Módulo `pos_ticket_designer`: diseñador de plantillas de ticket

Plantillas QWeb editables para los tickets del TPV de Odoo 20, con tres tipos:

| Tipo | Cuándo se imprime |
|------|-------------------|
| **Pre-ticket / pro forma** | Antes de cobrar (botón «Cuenta» / imprimir el pedido sin pagar). Incluye la leyenda «DOCUMENTO NO VÁLIDO COMO FACTURA». |
| **Factura simplificada** | Tras el cobro, cuando no corresponde factura completa. Muestra nº de factura simplificada, NIF del emisor, desglose de IVA e «IVA incluido». |
| **Factura simplificada - Plantilla 2** | Diseño alternativo de la simplificada: tabla de líneas con cabecera Cantidad / Descripción / Precio / Total, donde «Precio» es el precio unitario con IVA (descuentos y notas en sublínea). Se elige en Ajustes en lugar de la plantilla 1. |
| **Factura simplificada - Plantilla 3** | Diseño compacto de la simplificada: columnas C. / Descripción / Precio, donde «Precio» es el precio unitario con IVA (sin total por línea; p. ej. «2  Bolitana de chocolate  1,85»). Descripción a la izquierda, C. y Precio a la derecha; descuentos, notas y combos en línea aparte. Tipografía 8-10 pt (≈ 18-22 px en ticket de 512 px = 80 mm; 1 pt ≈ 2,26 px) con negrita en nombre del negocio, número y TOTAL. Se elige en Ajustes en lugar de la plantilla 1 o 2. |
| **Factura simplificada - RetailForce** | Simplificada con los elementos VERI*FACTU del artículo de RetailForce: bloque «QR tributario:» + QR fiscal + «VERI*FACTU» al principio del ticket, serie y número por separado, fecha de expedición, NIF y razón social, líneas Cant. / Descripción / Importe, TOTAL y desglose de base imponible y cuota por cada tipo de IVA. Ver «Plantilla RetailForce (VERI*FACTU)». Aparece en la lista después de la plantilla 3. |
| **Factura completa** | Tras el cobro si el pedido se marca «Facturar», si el cliente tiene NIF (opcional) o si el importe supera el límite de la factura simplificada. Incluye nombre, NIF y dirección del cliente. |

## Estructura

```
pos_ticket_designer/
├── __init__.py / __manifest__.py / hooks.py
├── security/ir.model.access.csv             # Lectura usuario TPV, escritura responsable TPV
├── data/pos_ticket_template_data.xml         # 3 plantillas por defecto (noupdate)
├── data/pos_ticket_template_simplified_2_data.xml / _3_data.xml  # Simplificada plantillas 2 y 3 (noupdate)
├── data/pos_ticket_template_simplified_retailforce_data.xml  # Simplificada «RetailForce» VERI*FACTU (noupdate)
├── data/pos_ticket_template_upgrade.xml      # Actualiza el bloque de logotipo en bases ya instaladas
├── models/
│   ├── pos_ticket_template.py   # Modelo pos.ticket.template + vista QWeb sincronizada + vista previa
│   ├── pos_config.py            # Plantilla por tipo, límite, regla «completa si hay NIF» y logotipo
│   ├── res_config_settings.py   # Campos related para Ajustes
│   ├── pos_session.py           # Carga pos.ticket.template en el TPV
│   ├── ir_ui_view.py            # Envía el QWeb de las plantillas elegidas al TPV
│   └── pos_order_receipt.py     # Tipo de ticket + render en servidor con fallback
├── views/
│   ├── pos_ticket_template_views.xml   # Lista, búsqueda, formulario con editor y ayuda, menú
│   └── res_config_settings_views.xml   # Bloque «Plantillas de ticket» en Ajustes del TPV
└── static/src/app/
    ├── utils/generate_printer_data.js   # Calcula tipo de ticket y plantilla en el TPV
    └── plugins/pos_ticket_printer_plugin.js  # Imprime con la plantilla elegida (fallback estándar)
```

## Cómo funciona

- Cada plantilla guarda su cuerpo QWeb y lo sincroniza con una vista QWeb (`ir.ui.view`,
  clave `pos_ticket_designer.ticket_template_<id>`), envuelta en `<html id="pos-receipt">` con los
  estilos estándar del ticket.
- Odoo 20 ya renderiza el ticket con plantillas QWeb del servidor que el TPV convierte a OWL
  (`registerPythonTemplate`). El módulo añade las plantillas elegidas a esa carga, de modo que el
  TPV las imprime con el mismo flujo estándar: iframe → imagen → impresora ESC/POS (o impresión web).
- En el servidor (ticket por e-mail, impresión desde backend) se usa la misma vista con `ir.qweb`.
- Si no hay plantilla seleccionada, la plantilla no se carga o su render falla, se usa el ticket
  estándar de Odoo.

## Logotipo

Todas las plantillas de datos (pre-ticket, simplificada 1, 2 y 3 y completa) imprimen el logotipo
centrado arriba, encima de los datos del negocio, a 224 px de ancho (≈ 35 mm sobre 512 px = 80 mm),
con la proporción original (`height: auto`, máximo 224 px de alto). Si no hay logotipo, no se deja hueco.

- **Ajustes → Plantillas de ticket → Logotipo del ticket**: casilla «Mostrar logotipo en el ticket»
  (`pos.config.ptd_show_logo`, activa por defecto) e imagen propia opcional (`pos.config.ptd_ticket_logo`).
- Prioridad: logotipo propio del diseñador → logotipo estándar del ticket de Odoo (`pos.config.logo`,
  «Receipt logo»: el logo personalizado del TPV si «usar información de ticket personalizada» está activo,
  si no el logo de la compañía). Así no hay que volver a subir el logo si ya está en la compañía.
- En la plantilla: `image['ptd_logo']` (data URI base64, o `False`). Se carga con los datos del
  `pos.config`, así que funciona sin conexión; en el servidor se calcula en `pos.order.receipt`.
- Bases ya instaladas: las plantillas noupdate no se reescriben con `-u`, pero
  `data/pos_ticket_template_upgrade.xml` ejecuta en cada actualización `_ptd_upgrade_logo_block`, que
  sustituye el bloque de logo antiguo por el nuevo **solo** en las plantillas que lo conservan sin tocar.
  Si editaste ese bloque a mano, cambia `image['logo']` por `image['ptd_logo']` en el editor.

## Uso

1. **Punto de venta → Configuración → Plantillas de ticket**: edita o duplica las plantillas (pestaña
   «Editor QWeb»; la pestaña «Variables disponibles» explica `order`, `lines`, `payments`, `extra_data`,
   `config`, `company`, `partner`, `image` y `conditions`). Botón **Previsualizar** para verlas con un
   pedido real.
2. **Punto de venta → Configuración → Ajustes → Plantillas de ticket**: elige la plantilla de cada tipo
   para el TPV, el límite de la factura simplificada (400 € por defecto) y si se emite factura completa
   cuando el cliente tiene NIF.
3. Cierra y vuelve a abrir la sesión del TPV (o recarga) para cargar los cambios.

Depende solo de `point_of_sale`; si `l10n_es_pos` está instalado se respeta su decisión de factura
simplificada, su número de factura y el límite configurado en la compañía.
