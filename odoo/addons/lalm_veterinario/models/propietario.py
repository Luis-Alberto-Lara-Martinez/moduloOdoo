# -*- coding: utf-8 -*-

from odoo import models, fields, api


class Propietario(models.Model):
    _name = "lalm_veterinario.propietario"
    _description = "Propietario de mascotas"
    _sql_constraints = [("email_unique", "unique(email)", "El email debe ser único")]

    # Campos simples
    name = fields.Char(string="Nombre Completo", required=True)
    email = fields.Char(string="Email")
    telefono = fields.Char(string="Teléfono", required=True)
    direccion = fields.Text(string="Dirección")
    ciudad = fields.Char(string="Ciudad")
    codigo_postal = fields.Char(string="Código Postal")
    fecha_registro = fields.Date(
        string="Fecha de Registro", default=fields.Date.today()
    )
    dni = fields.Char(string="DNI", required=True, unique=True)

    # Campos VIP (opcional)
    es_vip = fields.Boolean(
        string="Cliente VIP",
        default=False,
        help="Marca este propietario como cliente VIP",
    )
    nivel_vip = fields.Selection(
        [("bronce", "VIP Bronce"), ("plata", "VIP Plata"), ("oro", "VIP Oro")],
        string="Nivel VIP",
        help="Nivel de membresía VIP",
    )
    descuento_vip = fields.Float(
        string="Descuento VIP (%)",
        compute="_compute_descuento_vip",
        help="Porcentaje de descuento según nivel VIP",
    )
    fecha_afiliacion_vip = fields.Date(
        string="Fecha de Afiliación VIP", help="Cuándo se hizo cliente VIP"
    )
    notas_vip = fields.Text(
        string="Notas VIP", help="Notas especiales para clientes VIP"
    )

    # Relación one2many: Un propietario tiene muchas mascotas
    mascota_ids = fields.One2many(
        "lalm_veterinario.mascota", "propietario_id", string="Mascotas"
    )

    # Campo computado
    cantidad_pacientes = fields.Integer(
        string="Cantidad de Pacientes",
        compute="_compute_cantidad_pacientes",
        store=True,
    )

    @api.depends("mascota_ids")
    def _compute_cantidad_pacientes(self):
        for record in self:
            record.cantidad_pacientes = len(record.mascota_ids)

    @api.depends("nivel_vip")
    def _compute_descuento_vip(self):
        """Calcula el descuento basado en el nivel VIP"""
        for record in self:
            if record.nivel_vip == "bronce":
                record.descuento_vip = 5.0
            elif record.nivel_vip == "plata":
                record.descuento_vip = 10.0
            elif record.nivel_vip == "oro":
                record.descuento_vip = 15.0
            else:
                record.descuento_vip = 0.0

    def name_get(self):
        result = []
        for record in self:
            name = f"{record.name} ({record.telefono})"
            result.append((record.id, name))
        return result
