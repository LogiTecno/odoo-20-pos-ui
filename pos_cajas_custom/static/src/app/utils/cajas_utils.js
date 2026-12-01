/**
 * Utilidades compartidas del módulo pos_cajas_custom:
 *  - Ordenación alfabética / por secuencia.
 *  - Cálculo de las variables CSS (tamaños y fuentes) a partir de pos.config.
 */
import { localeCompare } from "@web/core/l10n/utils";

/** Tamaños predefinidos de los botones de categoría (ancho mínimo / alto). */
export const CATEGORY_SIZES = {
    small: { width: 90, height: 48 },
    normal: { width: 115, height: 64 }, // valores estándar de Odoo (115px / 4rem)
    large: { width: 150, height: 88 },
    xlarge: { width: 190, height: 112 },
};

/** Tamaños predefinidos de las tarjetas de producto (ancho mínimo / alto mínimo). */
export const PRODUCT_SIZES = {
    small: { width: 120, height: 64 },
    normal: { width: 160, height: 96 }, // valores estándar de Odoo (160px / 6rem)
    large: { width: 200, height: 128 },
    xlarge: { width: 250, height: 160 },
};

/** Equivalencia entre la selección de fuente del backend y la familia CSS. */
export const FONT_FAMILIES = {
    arial: "Arial, Helvetica, sans-serif",
    helvetica: "Helvetica, Arial, sans-serif",
    verdana: "Verdana, Geneva, sans-serif",
    tahoma: "Tahoma, Verdana, sans-serif",
    trebuchet: "'Trebuchet MS', Helvetica, sans-serif",
    georgia: "Georgia, 'Times New Roman', serif",
    times: "'Times New Roman', Times, serif",
    courier: "'Courier New', Courier, monospace",
    roboto: "Roboto, 'Helvetica Neue', Arial, sans-serif",
    system: "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif",
};

/** Limpia una familia tipográfica escrita a mano para que no rompa el atributo style. */
function sanitizeFontFamily(value) {
    return (value || "").replace(/[;{}<>"\\]/g, "").trim();
}

export function getFontFamily(selection, custom) {
    if (!selection || selection === "default") {
        return "";
    }
    if (selection === "custom") {
        return sanitizeFontFamily(custom);
    }
    return FONT_FAMILIES[selection] || "";
}

function positiveInt(value, fallback) {
    const n = parseInt(value, 10);
    return Number.isFinite(n) && n > 0 ? n : fallback;
}

function getSize(table, size, width, height) {
    if (size === "custom") {
        return {
            width: positiveInt(width, table.normal.width),
            height: positiveInt(height, table.normal.height),
        };
    }
    return table[size] || table.normal;
}

/**
 * Devuelve el contenido del atributo style con las variables CSS del módulo.
 * Las variables de fuente solo se definen si el usuario las configuró: así, si no
 * existen, la propiedad CSS se hereda y se mantiene el aspecto estándar del TPV.
 */
export function getCajasStyleVars(config) {
    if (!config) {
        return "";
    }
    const cat = getSize(
        CATEGORY_SIZES,
        config.cajas_category_button_size,
        config.cajas_category_button_width,
        config.cajas_category_button_height
    );
    const prod = getSize(
        PRODUCT_SIZES,
        config.cajas_product_button_size,
        config.cajas_product_button_width,
        config.cajas_product_button_height
    );
    const vars = [
        `--cajas-cat-w: ${cat.width}px`,
        `--cajas-cat-h: ${cat.height}px`,
        `--cajas-prod-w: ${prod.width}px`,
        `--cajas-prod-h: ${prod.height}px`,
    ];
    const catFont = getFontFamily(
        config.cajas_category_font_family,
        config.cajas_category_font_custom
    );
    const prodFont = getFontFamily(
        config.cajas_product_font_family,
        config.cajas_product_font_custom
    );
    if (catFont) {
        vars.push(`--cajas-cat-font: ${catFont}`);
    }
    if (prodFont) {
        vars.push(`--cajas-prod-font: ${prodFont}`);
    }
    const catFontSize = positiveInt(config.cajas_category_font_size, 0);
    const prodFontSize = positiveInt(config.cajas_product_font_size, 0);
    if (catFontSize) {
        vars.push(`--cajas-cat-font-size: ${catFontSize}px`);
    }
    if (prodFontSize) {
        vars.push(`--cajas-prod-font-size: ${prodFontSize}px`);
    }
    return vars.join("; ") + ";";
}

/**
 * Compara dos registros según el modo configurado.
 * - "alpha": por nombre (orden alfabético, sensible al idioma).
 * - "sequence": por el campo de secuencia indicado y, a igualdad, por nombre.
 */
export function compareByMode(a, b, mode, sequenceField) {
    if (mode === "sequence") {
        const diff = (a[sequenceField] || 0) - (b[sequenceField] || 0);
        if (diff) {
            return diff;
        }
    }
    return localeCompare(a.name || "", b.name || "");
}

/** Ordena (copia) una lista de pos.category según el modo de pos.config. */
export function sortCategories(categories, mode) {
    return [...categories].sort((a, b) => compareByMode(a, b, mode || "alpha", "sequence"));
}
