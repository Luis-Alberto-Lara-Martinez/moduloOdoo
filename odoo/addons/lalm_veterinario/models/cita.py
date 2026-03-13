# -*- coding: utf-8 -*-

from odoo import models, fields, api

from datetime import timedelta


class Cita(models.Model):
    _name = "lalm_veterinario.cita"
    _description = "Cita Veterinaria"
    _order = "fecha_cita desc"

    # Campos simples
    numero_cita = fields.Char(string="Número de Cita", readonly=True, copy=False)
    motivo = fields.Text(string="Motivo de la Cita", required=True)
    fecha_cita = fields.Datetime(string="Fecha y Hora de la Cita", required=True)
    estado = fields.Selection(
        [
            ("programada", "Programada"),
            ("completada", "Completada"),
            ("cancelada", "Cancelada"),
            ("no_asistio", "No asistió"),
        ],
        string="Estado",
        default="programada",
    )
    notas = fields.Text(string="Notas Adicionales")
    precio_total = fields.Float(
        string="Precio Total", compute="_compute_precio_total", store=True
    )

    # Relación many2one: Muchas citas pertenecen a una mascota
    mascota_id = fields.Many2one(
        "lalm_veterinario.mascota",
        string="Mascota",
        required=True,
        ondelete="cascade",
    )

    # Relación many2one: Muchas citas son atendidas por un veterinario (usuario)
    veterinario_id = fields.Many2one(
        "res.users", string="Veterinario Responsable", required=True
    )

    # Relación many2many: Una cita puede tener muchos servicios, un servicio muchas citas
    servicio_ids = fields.Many2many(
        "lalm_veterinario.servicio",
        "lalm_veterinario_servicio_cita_rel",
        "cita_id",
        "servicio_id",
        string="Servicios Realizados",
    )

    @api.model
    def create(self, vals):
        # Generar número de cita automáticamente
        if not vals.get("numero_cita"):
            vals["numero_cita"] = (
                self.env["ir.sequence"].next_by_code("lalm_veterinario.cita")
                or "CITA/000001"
            )
        return super().create(vals)

    @api.depends("servicio_ids")
    def _compute_precio_total(self):
        for record in self:
            record.precio_total = sum(
                servicio.precio for servicio in record.servicio_ids
            )

    @api.constrains("fecha_cita")
    def _check_fecha_futura(self):
        """Evita citas programadas en el pasado.

        Nota: durante la instalación/carga de datos demo Odoo usa un contexto
        especial (install_mode/module_demo). En ese caso evitamos bloquear la
        instalación por fechas fijas en demo.xml.
        """
        if self.env.context.get("install_mode") or self.env.context.get("module_demo"):
            return
        for record in self:
            if record.fecha_cita and record.estado == "programada":
                if record.fecha_cita < fields.Datetime.now():
                    raise ValueError("La fecha de la cita no puede ser en el pasado")

    def name_get(self):
        result = []
        for record in self:
            name = f"CITA {record.numero_cita} - {record.mascota_id.name}"
            result.append((record.id, name))
        return result
