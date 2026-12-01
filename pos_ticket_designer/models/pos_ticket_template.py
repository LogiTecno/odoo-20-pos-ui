# -*- coding: utf-8 -*-
import logging

from lxml import etree

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

_logger = logging.getLogger(__name__)

TICKET_TYPES = [
    ("pre_ticket", "Pre-ticket / pro forma (antes de cobrar)"),
    ("simplified", "Factura simplificada"),
    ("full", "Factura completa"),
]

# Prefijo de la clave (ir.ui.view.key) de las vistas QWeb generadas.
TEMPLATE_KEY_PREFIX = "pos_ticket_designer.ticket_template_"

DEFAULT_CONTENT = """<div class="w-100 text-center">
    <div class="text-large text-bold" t-out="company.get('name')"/>
    <div class="text-small">NIF: <t t-out="company.get('vat')"/></div>
</div>
<table class="w-100 mt-3">
    <tbody>
        <tr t-foreach="lines" t-as="line">
            <td class="text-start w-70"><t t-out="line['qty']"/> x <t t-out="line['product_data']['display_name']"/></td>
            <td class="text-end w-30" t-out="line['price_subtotal_incl']"/>
        </tr>
    </tbody>
</table>
<div class="w-100 text-end text-large text-bold mt-2">
    TOTAL <t t-out="extra_data['prices']['total_amount']"/>
</div>
"""


class PosTicketTemplate(models.Model):
    """Plantilla QWeb editable para los tickets del TPV.

    El contenido escrito por el usuario se guarda en ``arch_content`` y se
    sincroniza con una vista QWeb (ir.ui.view, type="qweb") cuya clave es
    ``template_key``. Esa vista es la que se renderiza:
      - en el servidor (ir.qweb) para el ticket por e-mail / impresión backend;
      - en el TPV, donde Odoo 20 convierte las plantillas QWeb del servidor en
        plantillas OWL (registerPythonTemplate) y las imprime por ESC/POS.
    """
    _name = "pos.ticket.template"
    _description = "Plantilla de ticket TPV"
    _inherit = ["pos.load.mixin"]
    _order = "type, sequence, name, id"

    name = fields.Char(string="Nombre", required=True)
    type = fields.Selection(TICKET_TYPES, string="Tipo", required=True, default="simplified")
    sequence = fields.Integer(string="Secuencia", default=10)
    active = fields.Boolean(string="Activa", default=True)
    company_id = fields.Many2one(
        "res.company", string="Compañía",
        help="Déjalo vacío para que la plantilla esté disponible en todas las compañías.",
    )
    arch_content = fields.Text(
        string="Contenido QWeb", required=True, default=DEFAULT_CONTENT,
        help="Cuerpo del ticket en QWeb. Se envuelve automáticamente en el contenedor "
             "<html id=\"pos-receipt\"> con los estilos estándar del ticket de Odoo.",
    )
    description = fields.Text(string="Notas internas")
    template_key = fields.Char(string="Clave técnica", readonly=True, copy=False, index=True)
    view_id = fields.Many2one(
        "ir.ui.view", string="Vista QWeb generada", readonly=True, copy=False, ondelete="set null",
    )
    preview_html = fields.Html(
        string="Vista previa", readonly=True, copy=False, sanitize=False,
        help="Resultado del último «Previsualizar» con un pedido real del TPV.",
    )
    preview_order_id = fields.Many2one(
        "pos.order", string="Pedido para previsualizar",
        help="Pedido usado para la vista previa. Si está vacío se usa el último pedido "
             "adecuado al tipo de plantilla.",
    )

    # ------------------------------------------------------------------
    # Validación y sincronización con ir.ui.view
    # ------------------------------------------------------------------
    @api.constrains("arch_content")
    def _check_arch_content(self):
        for template in self:
            try:
                etree.fromstring(f"<div>{template.arch_content or ''}</div>")
            except etree.XMLSyntaxError as e:
                raise ValidationError(_(
                    "El contenido QWeb de la plantilla «%(name)s» no es XML válido:\n%(error)s\n\n"
                    "Recuerda cerrar todas las etiquetas (<br/>, <img/>...) y no usar entidades "
                    "HTML como &nbsp; (usa &#160;).",
                    name=template.name, error=e,
                )) from e

    def _ptd_get_full_arch(self):
        self.ensure_one()
        return (
            f'<t t-name="{self.template_key}">'
            '<html id="pos-receipt">'
            '<head><meta charset="UTF-8"/>'
            '<t t-call="point_of_sale.pos_order_receipt_style"/>'
            '</head>'
            '<div class="ptd-receipt" style="padding-left: 3px; padding-right: 3px;">'
            f'{self.arch_content or ""}'
            '</div>'
            '</html>'
            '</t>'
        )

    def _ptd_sync_view(self):
        View = self.env["ir.ui.view"].sudo()
        for template in self.with_context(ptd_syncing=True):
            if not template.template_key:
                template.template_key = f"{TEMPLATE_KEY_PREFIX}{template.id}"
            vals = {
                "name": f"Ticket TPV: {template.name}",
                "type": "qweb",
                "key": template.template_key,
                "arch": template._ptd_get_full_arch(),
                "active": True,
            }
            if template.view_id:
                template.view_id.sudo().write(vals)
            else:
                existing = View.with_context(active_test=False).search(
                    [("key", "=", template.template_key)], limit=1)
                if existing:
                    existing.write(vals)
                    template.view_id = existing
                else:
                    template.view_id = View.create(vals)

    @api.model_create_multi
    def create(self, vals_list):
        templates = super().create(vals_list)
        templates._ptd_sync_view()
        return templates

    def write(self, vals):
        res = super().write(vals)
        if self.env.context.get("ptd_syncing"):
            return res
        if {"arch_content", "name"} & set(vals) or not all(t.view_id for t in self):
            self._ptd_sync_view()
        return res

    def unlink(self):
        views = self.sudo().mapped("view_id")
        res = super().unlink()
        views.unlink()
        return res

    def copy_data(self, default=None):
        vals_list = super().copy_data(default=default)
        for template, vals in zip(self, vals_list):
            vals.setdefault("name", _("%s (copia)", template.name))
        return vals_list

    # ------------------------------------------------------------------
    # Migración de plantillas existentes (bases ya instaladas)
    # ------------------------------------------------------------------
    _PTD_OLD_LOGO_BLOCK = (
        """<img t-if="image.get('logo')" t-att-src="image['logo']" class="mw-50 mb-2" alt="Logo"/>"""
    )
    _PTD_NEW_LOGO_BLOCK = (
        """<div t-if="image.get('ptd_logo')" class="w-100 mb-2"><img t-att-src="image['ptd_logo']" """
        """style="display: block; margin-left: auto; margin-right: auto; width: 224px; max-width: 100%; """
        """max-height: 224px; height: auto; object-fit: contain;" alt="Logotipo"/></div>"""
    )

    @api.model
    def _ptd_upgrade_logo_block(self):
        """Sustituye el bloque de logo antiguo por el nuevo (logo configurable, ~35 mm).

        Se llama desde data/pos_ticket_template_upgrade.xml en cada instalación o
        actualización. Solo toca las plantillas que conservan exactamente el bloque
        original, así que es idempotente y respeta las plantillas ya personalizadas.
        """
        templates = self.with_context(active_test=False).search(
            [("arch_content", "like", "image.get('logo')")])
        for template in templates:
            if self._PTD_OLD_LOGO_BLOCK in (template.arch_content or ""):
                template.arch_content = template.arch_content.replace(
                    self._PTD_OLD_LOGO_BLOCK, self._PTD_NEW_LOGO_BLOCK)
        return True

    # ------------------------------------------------------------------
    # Vista previa en el backend (render en servidor con ir.qweb)
    # ------------------------------------------------------------------
    def _ptd_find_preview_order(self):
        self.ensure_one()
        if self.preview_order_id:
            return self.preview_order_id
        Order = self.env["pos.order"]
        domain = [("lines", "!=", False)]
        if self.company_id:
            domain.append(("company_id", "=", self.company_id.id))
        if self.type == "pre_ticket":
            order = Order.search(domain + [("state", "=", "draft")], order="id desc", limit=1)
        elif self.type == "full":
            order = Order.search(domain + [("state", "!=", "draft"), ("partner_id.vat", "!=", False)],
                                 order="id desc", limit=1)
        else:
            order = Order.search(domain + [("state", "!=", "draft")], order="id desc", limit=1)
        return order or Order.search(domain, order="id desc", limit=1)

    def action_preview(self):
        for template in self:
            order = template._ptd_find_preview_order()
            if not order:
                raise UserError(_("No hay ningún pedido del TPV con líneas para generar la vista previa."))
            data = order.order_receipt_generate_data()
            try:
                html = self.env["ir.qweb"]._render(template.template_key, values=data)
            except Exception as e:  # noqa: BLE001 - mostramos el error al usuario
                raise UserError(_("Error al renderizar la plantilla:\n%s", e)) from e
            template.preview_html = html
        return True

    def action_open_ticket_settings(self):
        return self.env["ir.actions.actions"]._for_xml_id("point_of_sale.action_pos_configuration")

    # ------------------------------------------------------------------
    # Carga en el TPV (patrón _load_pos_data_* de Odoo 20)
    # ------------------------------------------------------------------
    @api.model
    def _load_pos_data_domain(self, data):
        config = data["pos.config"]
        return [("id", "in", config._ptd_get_selected_templates().ids)]

    @api.model
    def _load_pos_data_fields(self, config):
        return ["id", "name", "type", "template_key", "write_date"]
