# -*- coding: utf-8 -*-

from odoo import models, fields, api


class Mascota(models.Model):
    _name = "lalm_veterinario.mascota"
    _description = "Mascota (Paciente)"
    _order = "name asc"

    # Campos simples
    name = fields.Char(string="Nombre de la Mascota", required=True)
    especie = fields.Selection(
        [("perro", "Perro"), ("gato", "Gato"), ("ave", "Ave"), ("otro", "Otro")],
        string="Especie",
        required=True,
    )
    raza = fields.Char(string="Raza")
    color = fields.Char(string="Color")
    peso = fields.Float(string="Peso (kg)")
    fecha_nacimiento = fields.Date(string="Fecha de Nacimiento")
    microchip = fields.Char(string="Número de Microchip", unique=True)
    estado = fields.Selection(
        [("activo", "Activo"), ("inactivo", "Inactivo"), ("fallecido", "Fallecido")],
        string="Estado",
        default="activo",
    )
    notas = fields.Text(string="Notas Médicas")
    foto = fields.Binary(string="Foto de la Mascota", attachment=True)

    # Relación many2one: Muchos pacientes pertenecen a un propietario
    propietario_id = fields.Many2one(
        "lalm_veterinario.propietario",
        string="Propietario",
        required=False,
        ondelete="cascade",
    )

    # Propietario VIP (registro en modelo heredado lalm_veterinario.propietario.vip)
    propietario_vip_id = fields.Many2one(
        "lalm_veterinario.propietario.vip",
        string="Propietario VIP",
        ondelete="cascade",
    )

    # Relación one2many: Una mascota tiene muchas citas
    cita_ids = fields.One2many("lalm_veterinario.cita", "mascota_id", string="Citas")

    @api.constrains("peso")
    def _check_peso_positivo(self):
        for record in self:
            if record.peso and record.peso < 0:
                raise ValueError("El peso no puede ser negativo")

    @api.constrains("propietario_id", "propietario_vip_id")
    def _check_single_owner(self):
        for record in self:
            if bool(record.propietario_id) and bool(record.propietario_vip_id):
                raise ValueError(
                    "La mascota sólo puede tener un propietario: normal o VIP, no ambos."
                )
            if not record.propietario_id and not record.propietario_vip_id:
                raise ValueError(
                    "La mascota debe estar asignada a un propietario o a un propietario VIP."
                )

    def name_get(self):
        result = []
        for record in self:
            name = f"{record.name} ({record.especie})"
            result.append((record.id, name))
        return result
