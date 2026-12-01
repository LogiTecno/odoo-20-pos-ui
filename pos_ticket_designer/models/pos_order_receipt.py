# -*- coding: utf-8 -*-
import base64
import logging
from io import BytesIO
from urllib.parse import parse_qs, urlsplit

from odoo import models

try:
    import qrcode
except ImportError:  # pragma: no cover - point_of_sale ya depende de qrcode
    qrcode = None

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

    # ---------------- VERI*FACTU (plantilla «RetailForce») ----------------
    @staticmethod
    def _ptd_verifactu_url_from_barcode(barcode_url):
        """Extrae la URL de cotejo de la AEAT del campo de Odoo ``l10n_es_edi_verifactu_qr_code``.

        Ese campo (l10n_es_edi_verifactu_pos) NO es la URL de la AEAT, sino la ruta relativa
        ``/report/barcode/?barcode_type=QR&value=<URL AEAT codificada>&barLevel=M...``.
        Devuelve la URL de la AEAT (``https://.../ValidarQR?nif=..&numserie=..&fecha=..&importe=..``).
        """
        if not barcode_url or not isinstance(barcode_url, str):
            return False
        if "ValidarQR" in barcode_url and "barcode_type" not in barcode_url:
            return barcode_url
        values = parse_qs(urlsplit(barcode_url).query).get("value")
        return values[0] if values and values[0].startswith("http") else False

    @staticmethod
    def _ptd_qr_data_uri(value):
        """QR ISO/IEC 18004 con nivel de corrección M (art. 21 Orden HAC/1177/2024), PNG base64."""
        if not value or not qrcode:
            return False
        qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=8, border=0)
        qr.add_data(value)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode()

    @staticmethod
    def _ptd_split_series(number):
        """«SERIE/NÚMERO» → (serie, número). Si no hay «/», no hay serie separable."""
        number = (number or "").strip()
        if "/" in number:
            series, seq = number.rsplit("/", 1)
            return series, seq
        return False, number or False

    def _ptd_verifactu_data(self):
        """Datos VERI*FACTU para las plantillas. Solo hay QR si Odoo lo ha calculado
        (módulo estándar l10n_es_edi_verifactu_pos instalado y registro enviado a la AEAT)."""
        self.ensure_one()
        url = False
        if "l10n_es_edi_verifactu_qr_code" in self._fields:
            url = self._ptd_verifactu_url_from_barcode(self.l10n_es_edi_verifactu_qr_code)
        numserie = False
        if url:
            numserie = (parse_qs(urlsplit(url).query).get("numserie") or [False])[0]
        if not numserie and self.company_id._fields.get("l10n_es_edi_verifactu_required") \
                and self.company_id.l10n_es_edi_verifactu_required \
                and hasattr(self, "l10n_es_edi_verifactu_get_invoice_name"):
            # Mismo número que Odoo registra en la AEAT (factura o «<id TPV>/<secuencia>»).
            numserie = self.l10n_es_edi_verifactu_get_invoice_name()
        return url, numserie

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
        # Logotipo: el propio del diseñador (pos.config.ptd_ticket_logo) o, si no hay, el
        # logo estándar del ticket (pos.config.logo = logo del TPV o de la compañía).
        data.setdefault("image", {})["ptd_logo"] = self.config_id._ptd_get_logo_data_uri()
        # VERI*FACTU (plantilla «RetailForce»): URL de cotejo, QR nivel M y serie/número visibles.
        vf_url, vf_numserie = self._ptd_verifactu_data()
        series, seq = self._ptd_split_series(vf_numserie or data["extra_data"]["ptd_document_number"])
        data["extra_data"].update({
            "ptd_vf_url": vf_url,
            "ptd_vf_numserie": vf_numserie,
            "ptd_doc_series": series,
            "ptd_doc_seq": seq,
        })
        data["image"]["ptd_vf_qr"] = self._ptd_qr_data_uri(vf_url)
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
