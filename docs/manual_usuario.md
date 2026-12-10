# Manual de usuario (v1.0.0)
Para reservar: reservar(sistema, recurso, solicitante, fecha, inicio, fin).

Para cancelar (v1.1.0): cancelar(sistema, recurso, solicitante, fecha, inicio). Solo el titular.

Para consultar reservas (v1.2.0): `listar_reservas(sistema)` muestra todas las reservas activas. También puede filtrarse por recurso y fecha:

```python
reservas_a101 = listar_reservas(sistema, recurso="A-101", fecha=fecha)
```
