# -*- coding: utf-8 -*-
import logging

from odoo import models

_logger = logging.getLogger(__name__)


class PosOrderReceipt(models.AbstractModel):
    """Extiende el generador de tickets del servidor (pos.order.receipt, heredado por pos.order).

    - Añade a ``extra_data`` / ``conditions`` la información del tipo de ticket.
    - Renderiza la plantilla elegida en el TPV (con fallback al ticket estándar).
    La misma lógica existe en JS (static/src/app/utils/generate_printer_data.js).
    """
    _inherit = "pos.order.receipt"

    # ---------------- Tipo de ticket ----------------
    def _ptd_simplified_limit(self):
        self.ensure_one()
        company = self.company_id
        if "l10n_es_simplified_invoice_limit" in company._fields and company.l10n_es_simplified_invoice_limit:
            return company.l10n_es_simplified_invoice_limit
        return self.config_id.ptd_simplified_invoice_limit or 0.0

    def _ptd_is_generic_partner(self):
        """Cliente genérico de factura simplificada de l10n_es_pos (si existe)."""
        self.ensure_one()
        config = self.config_id
        if "simplified_partner_id" in config._fields and self.partner_id:
            return self.partner_id == config.simplified_partner_id
        return False

    def _ptd_get_ticket_type(self):
        self.ensure_one()
        if self.state == "draft":
            return "pre_ticket"
        partner = self.partner_id if not self._ptd_is_generic_partner() else False
        # l10n_es_pos ya decidió que es una factura simplificada.
        if "is_l10n_es_simplified_invoice" in self._fields and self.is_l10n_es_simplified_invoice:
            return "simplified"
        if partner and (self.to_invoice or (self.config_id.ptd_full_if_partner_vat and partner.vat)):
            return "full"
        limit = self._ptd_simplified_limit()
        if limit and abs(self.amount_total) > limit:
            return "full"
        return "simplified"

    def _ptd_document_number(self):
        self.ensure_one()
        if "account_move" in self._fields and self.account_move:
            return self.account_move.name
        return self.pos_reference or self.name

    # ---------------- Datos y render ----------------
    def order_receipt_generate_data(self, basic_receipt=False):
        data = super().order_receipt_generate_data(basic_receipt)
        ticket_type = self._ptd_get_ticket_type()
        template = self.config_id._ptd_get_template_for_type(ticket_type)
        partner = self.partner_id
        data["extra_data"].update({
            "ptd_ticket_type": ticket_type,
            "ptd_template_key": template.template_key if template else False,
            "ptd_document_number": self._ptd_document_number(),
            "ptd_simplified_limit": self._ptd_simplified_limit(),
            "ptd_partner_has_vat": bool(partner and partner.vat),
            "ptd_partner_country_name": partner.country_id.name if partner and partner.country_id else False,
            "ptd_partner_state_name": partner.state_id.name if partner and partner.state_id else False,
        })
        data["conditions"].update({
            "ptd_is_pre_ticket": ticket_type == "pre_ticket",
            "ptd_is_simplified": ticket_type == "simplified",
            "ptd_is_full": ticket_type == "full",
        })
        return data

    def order_receipt_generate_html(self, basic_receipt=False):
        data = self.order_receipt_generate_data(basic_receipt)
        key = data["extra_data"].get("ptd_template_key")
        if key:
            try:
                return self.env["ir.qweb"]._render(key, values=data)
            except Exception:  # noqa: BLE001 - fallback al ticket estándar
                _logger.exception("pos_ticket_designer: error al renderizar %s; se usa el ticket estándar", key)
        return super().order_receipt_generate_html(basic_receipt)
