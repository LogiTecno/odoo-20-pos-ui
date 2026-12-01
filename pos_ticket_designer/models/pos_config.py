# -*- coding: utf-8 -*-
from odoo import api, fields, models

PTD_CONFIG_FIELDS = [
    "ptd_pre_ticket_template_id",
    "ptd_simplified_template_id",
    "ptd_full_template_id",
    "ptd_simplified_invoice_limit",
    "ptd_full_if_partner_vat",
]

TEMPLATE_DOMAIN = "[('type', '=', '%s'), '|', ('company_id', '=', False), ('company_id', '=', company_id)]"


class PosConfig(models.Model):
    _inherit = "pos.config"

    ptd_pre_ticket_template_id = fields.Many2one(
        "pos.ticket.template", string="Plantilla pre-ticket",
        domain=TEMPLATE_DOMAIN % "pre_ticket", ondelete="set null",
        help="Ticket que se imprime antes de cobrar (botón «Cuenta» / pro forma). "
             "Vacío = ticket estándar de Odoo.",
    )
    ptd_simplified_template_id = fields.Many2one(
        "pos.ticket.template", string="Plantilla factura simplificada",
        domain=TEMPLATE_DOMAIN % "simplified", ondelete="set null",
        help="Ticket tras el cobro cuando no se emite factura completa. Vacío = ticket estándar.",
    )
    ptd_full_template_id = fields.Many2one(
        "pos.ticket.template", string="Plantilla factura completa",
        domain=TEMPLATE_DOMAIN % "full", ondelete="set null",
        help="Ticket tras el cobro con datos del cliente (nombre, NIF y dirección). "
             "Vacío = ticket estándar.",
    )
    ptd_simplified_invoice_limit = fields.Float(
        string="Límite factura simplificada", default=400.0,
        help="Importe (IVA incluido) a partir del cual se usa la plantilla de factura completa. "
             "En España el límite general es 400 € (3.000 € en algunos sectores como comercio "
             "minorista u hostelería). Si l10n_es_pos está instalado se usa el límite de la "
             "compañía. 0 = sin límite.",
    )
    ptd_full_if_partner_vat = fields.Boolean(
        string="Factura completa si el cliente tiene NIF", default=True,
        help="Si está marcado, un pedido pagado con cliente que tiene NIF se imprime con la "
             "plantilla de factura completa. Si no, solo cuando el pedido se marca «Facturar» "
             "o supera el límite.",
    )

    def _ptd_get_selected_templates(self):
        templates = self.env["pos.ticket.template"]
        for config in self:
            templates |= (
                config.ptd_pre_ticket_template_id
                | config.ptd_simplified_template_id
                | config.ptd_full_template_id
            )
        return templates.filtered("active")

    def _ptd_get_template_for_type(self, ticket_type):
        self.ensure_one()
        template = {
            "pre_ticket": self.ptd_pre_ticket_template_id,
            "simplified": self.ptd_simplified_template_id,
            "full": self.ptd_full_template_id,
        }.get(ticket_type)
        return template if template and template.active and template.template_key else False

    def _ptd_assign_default_templates(self):
        Template = self.env["pos.ticket.template"]
        for config in self:
            company_domain = ["|", ("company_id", "=", False), ("company_id", "=", config.company_id.id)]
            vals = {}
            for ticket_type, fname in (
                ("pre_ticket", "ptd_pre_ticket_template_id"),
                ("simplified", "ptd_simplified_template_id"),
                ("full", "ptd_full_template_id"),
            ):
                if not config[fname]:
                    template = Template.search([("type", "=", ticket_type)] + company_domain, limit=1)
                    if template:
                        vals[fname] = template.id
            if vals:
                config.write(vals)

    @api.model_create_multi
    def create(self, vals_list):
        configs = super().create(vals_list)
        configs._ptd_assign_default_templates()
        return configs

    @api.model
    def _load_pos_data_fields(self, config):
        fields_list = super()._load_pos_data_fields(config)
        # Lista vacía = todos los campos; solo añadimos si otro módulo la ha restringido.
        if fields_list:
            fields_list = list(fields_list) + [f for f in PTD_CONFIG_FIELDS if f not in fields_list]
        return fields_list
