# -*- coding: utf-8 -*-
{
    "name": "lalm_veterinario",
    "summary": "Módulo de gestión de una clínica veterinaria",
    "description": """
        Módulo para la gestión completa de una clínica veterinaria.
        Incluye:
            - Gestión de propietarios
            - Registro de mascotas
            - Administración de servicios veterinarios
            - Programación y control de citas
    """,
    "author": "Luis Alberto Lara Martinez",
    "category": "Healthcare",
    "version": "1.0",
    "depends": ["base"],
    "images": ["static/description/icon.png"],
    "data": [
        "security/lalm_security.xml",
        "security/ir.model.access.csv",
        "views/views.xml",
        "views/propietario_views.xml",
        "views/propietario_vip_views.xml",
        "views/templates.xml",
        "views/mascota_views.xml",
        "views/mascota_views_inherit.xml",
        "views/servicio_views.xml",
        "views/cita_views.xml",
    ],
    "demo": [
        "demo/demo.xml",
    ],
    "installable": True,
    "application": True,
}
