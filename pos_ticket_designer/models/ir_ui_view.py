# -*- coding: utf-8 -*-
import logging
import re

from odoo import api, models

_logger = logging.getLogger(__name__)


class IrUiView(models.Model):
    _inherit = "ir.ui.view"

    @api.model
    def _load_pos_data_read(self, records, config):
        """Envía al TPV las plantillas de ticket seleccionadas en el TPV.

        Odoo 20 envía al TPV el QWeb compilado de los tickets (clave + plantilla) y
        el TPV lo registra como plantilla OWL con registerPythonTemplate. Añadimos
        las plantillas elegidas en este TPV con el mismo formato. Un error en una
        plantilla no debe impedir abrir el TPV: se registra y se omite (el TPV usará
        el ticket estándar).
        """
        read_records = super()._load_pos_data_read(records, config)
        if not config:
            return read_records
        templates = config.sudo()._ptd_get_selected_templates()
        loaded_keys = {r.get("key") for r in read_records}
        for template in templates:
            key = template.template_key
            if not key or key in loaded_keys:
                continue
            try:
                template_string = self.env["ir.qweb"]._get_template(key)[1]
            except Exception:  # noqa: BLE001
                _logger.exception("pos_ticket_designer: no se pudo cargar la plantilla %s", key)
                continue
            # OWL usa t-out; t-esc es un alias heredado que convertimos por compatibilidad.
            template_string = re.sub(r"\bt-esc(\s*=)", r"t-out\1", template_string)
            read_records.append({"key": key, "_template": template_string})
            loaded_keys.add(key)
        return read_records
