# -*- coding: utf-8 -*-

from odoo import models, fields, api


class PropietarioVIP(models.Model):
    """Herencia especializada para propietarios VIP con funcionalidades exclusivas.
    Solo pueden crearse propietarios que sean marcados como VIP."""

    _name = "lalm_veterinario.propietario.vip"
    _inherit = "lalm_veterinario.propietario"
    _description = "Propietario VIP - Programa de Fidelización"

    # Campos adicionales específicos de VIP
    descuento_acumulado = fields.Float(
        string="Descuento Total Acumulado ($)",
        compute="_compute_descuento_acumulado",
        help="Total de dinero ahorrado en descuentos VIP",
    )
    puntos_fidelizacion = fields.Integer(
        string="Puntos de Fidelización",
        default=0,
        help="Puntos acumulados para futuras compras",
    )
    fecha_proximo_beneficio = fields.Date(
        string="Próximo Beneficio VIP",
        compute="_compute_fecha_proximo_beneficio",
        help="Fecha del próximo beneficio según nivel",
    )

    @api.model
    def create(self, vals):
        """Solo permite crear propietarios si es_vip=True"""
        if not vals.get("es_vip"):
            raise ValueError(
                "Solo se pueden crear propietarios VIP en este modelo. "
                "Marque 'es_vip' como verdadero."
            )
        if not vals.get("nivel_vip"):
            raise ValueError("Debe seleccionar un nivel VIP (Bronce, Plata, Oro)")

        # Asignar puntos iniciales según nivel
        nivel = vals.get("nivel_vip")
        if nivel == "bronce":
            vals["puntos_fidelizacion"] = 100
        elif nivel == "plata":
            vals["puntos_fidelizacion"] = 250
        elif nivel == "oro":
            vals["puntos_fidelizacion"] = 500

        return super().create(vals)

    @api.depends("nivel_vip", "mascota_ids", "descuento_vip")
    def _compute_descuento_acumulado(self):
        """Calcula el descuento total acumulado basado en número de mascotas y nivel VIP"""
        for record in self:
            if record.es_vip:
                num_mascotas = len(record.mascota_ids)
                # Descuento base + bonificación por número de mascotas
                descuento_base = record.descuento_vip
                descuento_mascotas = num_mascotas * 2  # 2% extra por mascota
                descuento_estimado = (
                    (descuento_base + descuento_mascotas) * num_mascotas * 45
                )  # promedio consulta 45€
                record.descuento_acumulado = descuento_estimado
            else:
                record.descuento_acumulado = 0.0

    @api.depends("fecha_afiliacion_vip", "nivel_vip")
    def _compute_fecha_proximo_beneficio(self):
        """Calcula cuándo se renuevan los beneficios según el nivel"""
        from datetime import datetime, timedelta

        for record in self:
            if record.fecha_afiliacion_vip and record.es_vip:
                fecha_base = record.fecha_afiliacion_vip
                # Renovación anual para Bronce, semestral para Plata, trimestral para Oro
                if record.nivel_vip == "bronce":
                    dias = 365
                elif record.nivel_vip == "plata":
                    dias = 180
                elif record.nivel_vip == "oro":
                    dias = 90
                else:
                    dias = 365

                proximo_beneficio = datetime.strptime(
                    str(fecha_base), "%Y-%m-%d"
                ) + timedelta(days=dias)
                record.fecha_proximo_beneficio = proximo_beneficio.date()
            else:
                record.fecha_proximo_beneficio = None

    def calcular_beneficio_especial(self):
        """Método especial: calcula beneficio adicional por cada cita completada"""
        for record in self:
            if record.es_vip:
                # Contar citas completadas
                citas_completadas = self.env["lalm_veterinario.cita"].search_count(
                    [
                        ("mascota_id.propietario_id", "=", record.id),
                        ("estado", "=", "completada"),
                    ]
                )
                # Bonus: 1 punto por cita completada
                record.puntos_fidelizacion += citas_completadas

    @api.constrains("es_vip")
    def _check_solo_vip(self):
        """Valida que todos los registros en este modelo sean VIP"""
        for record in self:
            if not record.es_vip:
                raise ValueError(
                    "Los propietarios en este modelo DEBEN ser VIP. "
                    "Use el modelo propietario regular para propietarios no-VIP."
                )

    # One2many para enlazar mascotas asignadas específicamente a propietarios VIP
    mascota_vip_ids = fields.One2many(
        "lalm_veterinario.mascota", "propietario_vip_id", string="Mascotas VIP"
    )
