/**
 * Parche de GeneratePrinterData (point_of_sale, Odoo 20).
 *
 * GeneratePrinterData es la copia JS de pos.order.receipt (Python) y prepara los
 * datos del ticket (order, lines, payments, extra_data, config, company, partner,
 * image, conditions). Añadimos el tipo de ticket y la clave de la plantilla
 * elegida en el TPV, con la misma lógica que models/pos_order_receipt.py.
 */
import { patch } from "@web/core/utils/patch";
import { GeneratePrinterData } from "@point_of_sale/app/utils/printer/generate_printer_data";

/** Devuelve el registro pos.ticket.template de un campo Many2one de pos.config. */
export function getPtdTemplate(models, config, fieldName) {
    let template = config?.[fieldName];
    if (template && typeof template !== "object") {
        template = models?.["pos.ticket.template"]?.get(template);
    }
    if (!template) {
        const rawId = config?.raw?.[fieldName];
        template = rawId ? models?.["pos.ticket.template"]?.get(rawId) : null;
    }
    return template?.template_key ? template : null;
}

const FIELD_BY_TYPE = {
    pre_ticket: "ptd_pre_ticket_template_id",
    simplified: "ptd_simplified_template_id",
    full: "ptd_full_template_id",
};

patch(GeneratePrinterData.prototype, {
    _ptdSimplifiedLimit() {
        const companyLimit = this.company?.l10n_es_simplified_invoice_limit;
        if (companyLimit) {
            return companyLimit;
        }
        return this.config?.ptd_simplified_invoice_limit || 0;
    },

    _ptdGetTicketType() {
        const order = this.order;
        if (!order.finalized) {
            return "pre_ticket";
        }
        const config = this.config;
        let partner = order.partner_id || null;
        const genericPartnerId = config?.simplified_partner_id?.id ?? config?.raw?.simplified_partner_id;
        if (partner && genericPartnerId && partner.id === genericPartnerId) {
            partner = null; // cliente genérico de factura simplificada (l10n_es_pos)
        }
        if (order.is_l10n_es_simplified_invoice) {
            return "simplified"; // l10n_es_pos ya lo ha decidido
        }
        if (partner && (order.to_invoice || (config?.ptd_full_if_partner_vat && partner.vat))) {
            return "full";
        }
        const limit = this._ptdSimplifiedLimit();
        const total = Math.abs(order.priceIncl ?? order.amount_total ?? 0);
        if (limit && total > limit) {
            return "full";
        }
        return "simplified";
    },

    generateReceiptData() {
        const data = super.generateReceiptData(...arguments);
        try {
            const order = this.order;
            const ticketType = this._ptdGetTicketType();
            const template = getPtdTemplate(this.models, this.config, FIELD_BY_TYPE[ticketType]);
            const partner = order.partner_id;
            data.extra_data = {
                ...data.extra_data,
                ptd_ticket_type: ticketType,
                ptd_template_key: template ? template.template_key : false,
                ptd_document_number:
                    order.invoice_name ||
                    data.extra_data?.invoice_name ||
                    order.pos_reference ||
                    order.name ||
                    "",
                ptd_simplified_limit: this._ptdSimplifiedLimit(),
                ptd_partner_has_vat: Boolean(partner?.vat),
                ptd_partner_country_name: partner?.country_id?.name || false,
                ptd_partner_state_name: partner?.state_id?.name || false,
            };
            data.conditions = {
                ...data.conditions,
                ptd_is_pre_ticket: ticketType === "pre_ticket",
                ptd_is_simplified: ticketType === "simplified",
                ptd_is_full: ticketType === "full",
            };
        } catch (error) {
            // Nunca bloqueamos la impresión: sin clave se usa el ticket estándar.
            console.error("pos_ticket_designer: error al preparar los datos del ticket", error);
        }
        return data;
    },
});
