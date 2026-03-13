# -*- coding: utf-8 -*-

from odoo import models, fields, api


class Servicio(models.Model):
    _name = "lalm_veterinario.servicio"
    _description = "Servicio Veterinario"
    _order = "precio desc"

    # Campos simples
    name = fields.Char(string="Nombre del Servicio", required=True)
    codigo = fields.Char(string="Código", unique=True)
    descripcion = fields.Text(string="Descripción")
    precio = fields.Float(string="Precio Base", required=True)
    duracion_minutos = fields.Integer(string="Duración (minutos)", default=30)
    activo = fields.Boolean(string="Activo", default=True)
    categoria = fields.Selection(
        [
            ("consulta", "Consulta"),
            ("vacuna", "Vacuna"),
            ("cirugia", "Cirugía"),
            ("estetica", "Estética"),
            ("otro", "Otro"),
        ],
        string="Categoría",
        required=True,
    )
    imagen = fields.Binary(string="Imagen")

    # Relación many2many: Un servicio puede estar en muchas citas, una cita puede tener muchos servicios
    cita_ids = fields.Many2many(
        "lalm_veterinario.cita",
        "lalm_veterinario_servicio_cita_rel",
        "servicio_id",
        "cita_id",
        string="Citas",
    )

    @api.constrains("precio")
    def _check_precio_positivo(self):
        for record in self:
            if record.precio < 0:
                raise ValueError("El precio no puede ser negativo")

    @api.constrains("duracion_minutos")
    def _check_duracion_positiva(self):
        for record in self:
            if record.duracion_minutos < 0:
                raise ValueError("La duración no puede ser negativa")

    def name_get(self):
        result = []
        for record in self:
            name = f"{record.name} - ${record.precio}"
            result.append((record.id, name))
        return result
