/**
 * Parche de GeneratePrinterData (point_of_sale, Odoo 20).
 *
 * GeneratePrinterData es la copia JS de pos.order.receipt (Python) y prepara los
 * datos del ticket (order, lines, payments, extra_data, config, company, partner,
 * image, conditions). Añadimos el tipo de ticket y la clave de la plantilla
 * elegida en el TPV, con la misma lógica que models/pos_order_receipt.py.
 */
/* global QRCode */
import { patch } from "@web/core/utils/patch";
import { GeneratePrinterData } from "@point_of_sale/app/utils/printer/generate_printer_data";
import { generateQRCodeDataUrl, imageDataUri } from "@point_of_sale/utils";

/**
 * Convierte el valor de un campo Image cargado en el TPV en una data URI.
 * Admite base64 en texto, objeto {content} (como pos.config.logo) o data URI.
 */
export function ptdImageToDataUri(value) {
    const content = value && typeof value === "object" ? value.content : value;
    if (!content || typeof content !== "string") {
        return false;
    }
    return content.startsWith("data:") ? content : imageDataUri(content) || false;
}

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

/**
 * VERI*FACTU (plantilla «RetailForce»). El campo estándar pos.order.l10n_es_edi_verifactu_qr_code
 * (módulo l10n_es_edi_verifactu_pos) es la ruta relativa
 * «/report/barcode/?barcode_type=QR&value=<URL AEAT codificada>&barLevel=M...».
 * Devuelve la URL de cotejo de la AEAT que va dentro del QR, o false.
 */
export function ptdVerifactuUrl(barcodeUrl) {
    if (!barcodeUrl || typeof barcodeUrl !== "string") {
        return false;
    }
    if (barcodeUrl.includes("ValidarQR") && !barcodeUrl.includes("barcode_type")) {
        return barcodeUrl;
    }
    const query = barcodeUrl.includes("?") ? barcodeUrl.slice(barcodeUrl.indexOf("?") + 1) : "";
    const value = new URLSearchParams(query).get("value");
    return value && value.startsWith("http") ? value : false;
}

/** «SERIE/NÚMERO» → [serie, número]; sin «/» no hay serie separable. */
export function ptdSplitSeries(number) {
    const text = String(number || "").trim();
    const pos = text.lastIndexOf("/");
    return pos >= 0 ? [text.slice(0, pos), text.slice(pos + 1)] : [false, text || false];
}

/** QR ISO/IEC 18004 nivel M (art. 21 Orden HAC/1177/2024) como data URI SVG (sin conexión). */
function ptdVerifactuQr(url) {
    if (!url) {
        return false;
    }
    try {
        const correctLevel = typeof QRCode !== "undefined" ? QRCode.CorrectLevel.M : undefined;
        return generateQRCodeDataUrl(url, { width: 248, height: 248, correctLevel }) || false;
    } catch (error) {
        console.error("pos_ticket_designer: no se pudo generar el QR VERI*FACTU", error);
        return false;
    }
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
            // Logotipo: propio del diseñador (ptd_ticket_logo) o el estándar del ticket
            // (pos.config.logo -> receiptLogoUrl). Va en base64: funciona sin conexión.
            const config = this.config;
            data.image = {
                ...data.image,
                ptd_logo: config?.ptd_show_logo
                    ? ptdImageToDataUri(config.ptd_ticket_logo) || data.image?.logo || false
                    : false,
            };
            // VERI*FACTU: solo hay QR si Odoo ya tiene el registro enviado (l10n_es_edi_verifactu_pos);
            // el número impreso es el mismo que se registra en la AEAT.
            const vfUrl = ptdVerifactuUrl(order.l10n_es_edi_verifactu_qr_code);
            let vfNumserie = false;
            if (vfUrl) {
                try {
                    vfNumserie = new URL(vfUrl).searchParams.get("numserie") || false;
                } catch {
                    vfNumserie = false;
                }
            }
            if (!vfNumserie && this.company?.l10n_es_edi_verifactu_required && !order.to_invoice) {
                // Igual que pos.order._l10n_es_edi_verifactu_get_simplified_invoice_name()
                const seq = order.sequence_number;
                vfNumserie = seq ? `${config.id}/${String(seq).padStart(6, "0")}` : false;
            }
            const [series, seq] = ptdSplitSeries(vfNumserie || data.extra_data.ptd_document_number);
            data.extra_data = {
                ...data.extra_data,
                ptd_vf_url: vfUrl,
                ptd_vf_numserie: vfNumserie,
                ptd_doc_series: series,
                ptd_doc_seq: seq,
            };
            data.image = { ...data.image, ptd_vf_qr: ptdVerifactuQr(vfUrl) };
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
