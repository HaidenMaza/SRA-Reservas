"""SRA - Sistema de Reserva de Aulas. Modulo principal (v1.0.0)."""
import json, os
from datetime import date, time

__version__ = "1.2.0"
RUTA_CFG = os.path.join(os.path.dirname(__file__), "..", "config", "horario.json")


class ErrorDeContrato(Exception):
    """Precondicion violada: la operacion se rechaza."""


def cargar_horario():
    with open(RUTA_CFG, encoding="utf-8") as f:
        c = json.load(f)
    return time.fromisoformat(c["apertura"]), time.fromisoformat(c["cierre"])


def invariante(sistema):
    por_clave = {}
    for r in sistema["reservas"]:
        assert r["recurso"] in sistema["recursos"], "INV1"
        assert r["solicitante"] in sistema["solicitantes"], "INV1"
        assert r["inicio"] < r["fin"], "INV2"
        for o in por_clave.setdefault((r["recurso"], r["fecha"]), []):
            assert not (r["inicio"] < o["fin"] and o["inicio"] < r["fin"]), "INV3"
        por_clave[(r["recurso"], r["fecha"])].append(r)


def reservar(sistema, recurso, solicitante, fecha, inicio, fin):
    apertura, cierre = cargar_horario()
    if recurso not in sistema["recursos"]:
        raise ErrorDeContrato("PRE1: recurso inexistente")
    if solicitante not in sistema["solicitantes"]:
        raise ErrorDeContrato("PRE2: solicitante no identificado")
    if fecha < sistema["hoy"]:
        raise ErrorDeContrato("PRE3: fecha en el pasado")
    if not inicio < fin:
        raise ErrorDeContrato("PRE4: inicio debe ser menor que fin")
    if inicio < apertura or fin > cierre:
        raise ErrorDeContrato("PRE5: fuera del horario institucional")
    for r in sistema["reservas"]:
        if r["recurso"] == recurso and r["fecha"] == fecha \
                and inicio < r["fin"] and r["inicio"] < fin:
            raise ErrorDeContrato("PRE6: solapamiento con otra reserva")
    antes = list(sistema["reservas"])
    nueva = {"recurso": recurso, "solicitante": solicitante,
             "fecha": fecha, "inicio": inicio, "fin": fin}
    sistema["reservas"].append(nueva)
    assert len(sistema["reservas"]) == len(antes) + 1, "POST1"
    assert sistema["reservas"][-1] == nueva, "POST2"
    assert sistema["reservas"][:-1] == antes, "POST3"
    invariante(sistema)
    return nueva


def cancelar(sistema, recurso, solicitante, fecha, inicio):
    """CR-001: cancela una reserva existente (solo su titular)."""
    objetivo = None
    for r in sistema["reservas"]:
        if r["recurso"] == recurso and r["fecha"] == fecha and r["inicio"] == inicio:
            objetivo = r
    if objetivo is None:
        raise ErrorDeContrato("PRE7: la reserva no existe")
    if objetivo["solicitante"] != solicitante:
        raise ErrorDeContrato("PRE8: solo el titular puede cancelar")
    antes = list(sistema["reservas"])
    sistema["reservas"].remove(objetivo)
    assert len(sistema["reservas"]) == len(antes) - 1, "POST4"
    assert objetivo not in sistema["reservas"], "POST5"
    assert all(r in antes for r in sistema["reservas"]), "POST6"
    invariante(sistema)
    return objetivo

def listar_reservas(sistema, recurso=None, fecha=None):
    """RF-06: consulta reservas activas con filtro opcional por recurso y fecha."""
    if recurso is not None and recurso not in sistema["recursos"]:
        raise ErrorDeContrato("PRE9: recurso inexistente en consulta")
    antes = list(sistema["reservas"])
    resultado = [
        r for r in sistema["reservas"]
        if (recurso is None or r["recurso"] == recurso)
        and (fecha is None or r["fecha"] == fecha)
    ]
    resultado.sort(key=lambda r: (r["fecha"], r["inicio"]))
    assert sistema["reservas"] == antes, "POST7"
    invariante(sistema)
    return resultado