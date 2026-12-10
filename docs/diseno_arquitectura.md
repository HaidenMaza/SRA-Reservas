# Diseno (v1.0.0)
Capas: Interfaz (futura) -> Logica (src/reservas.py) -> Datos (data/recursos.json).
Configuracion externa: config/horario.json. Contrato: PRE1-PRE6, POST1-POST3, INV1-INV3.
CR-001: nueva operacion cancelar() con PRE7-PRE8, POST4-POST6.

RF-06: `listar_reservas(sistema, recurso=None, fecha=None)` consulta las reservas activas y permite filtrarlas opcionalmente por recurso y fecha. Devuelve los resultados ordenados por fecha y hora de inicio sin modificar el estado del sistema.