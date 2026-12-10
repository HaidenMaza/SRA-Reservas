import sys, os, unittest
from datetime import date, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from reservas import reservar, cancelar, listar_reservas, ErrorDeContrato

HOY = date(2026, 12, 3)


def sistema():
    return {"hoy": HOY,
            "recursos": {"A-101", "A-102", "LAB-1"},
            "solicitantes": {"haiden.maza", "juan.roman"},
            "reservas": [{"recurso": "A-101", "solicitante": "juan.roman",
                          "fecha": date(2026, 12, 7),
                          "inicio": time(10), "fin": time(12)}]}


class TestReservas(unittest.TestCase):
    F = date(2026, 12, 7)

    def test_cp1_reserva_valida(self):
        s = sistema(); reservar(s, "A-102", "haiden.maza", self.F, time(10), time(12))
        self.assertEqual(len(s["reservas"]), 2)

    def test_cp2_contigua(self):
        s = sistema(); reservar(s, "A-101", "haiden.maza", self.F, time(12), time(14))
        self.assertEqual(len(s["reservas"]), 2)

    def test_cp3_solapada(self):
        s = sistema()
        with self.assertRaises(ErrorDeContrato):
            reservar(s, "A-101", "haiden.maza", self.F, time(11), time(13))
        self.assertEqual(len(s["reservas"]), 1)

    def test_cp4_recurso_inexistente(self):
        with self.assertRaises(ErrorDeContrato):
            reservar(sistema(), "X-999", "haiden.maza", self.F, time(8), time(9))

    def test_cp5_solicitante_desconocido(self):
        with self.assertRaises(ErrorDeContrato):
            reservar(sistema(), "A-102", "anonimo", self.F, time(8), time(9))

    def test_cp6_fecha_pasada(self):
        with self.assertRaises(ErrorDeContrato):
            reservar(sistema(), "A-102", "haiden.maza", date(2026, 12, 1), time(8), time(9))

    def test_cp7_fuera_de_horario(self):
        with self.assertRaises(ErrorDeContrato):
            reservar(sistema(), "A-102", "haiden.maza", self.F, time(20), time(22))

    def test_cp8_cancelar_valida(self):
        s = sistema(); cancelar(s, "A-101", "juan.roman", self.F, time(10))
        self.assertEqual(len(s["reservas"]), 0)

    def test_cp9_cancelar_inexistente(self):
        with self.assertRaises(ErrorDeContrato):
            cancelar(sistema(), "A-101", "juan.roman", self.F, time(15))

    def test_cp10_cancelar_no_titular(self):
        s = sistema()
        with self.assertRaises(ErrorDeContrato):
            cancelar(s, "A-101", "haiden.maza", self.F, time(10))
        self.assertEqual(len(s["reservas"]), 1)

    def test_cp11_liberar_y_reservar(self):
        s = sistema(); cancelar(s, "A-101", "juan.roman", self.F, time(10))
        reservar(s, "A-101", "haiden.maza", self.F, time(10), time(12))
        self.assertEqual(s["reservas"][0]["solicitante"], "haiden.maza")

    def test_cp12_listar_todas(self):
        s = sistema(); reservar(s, "A-102", "haiden.maza", self.F, time(8), time(9))
        res = listar_reservas(s)
        self.assertEqual(len(res), 2)
        self.assertEqual(res[0]["inicio"], time(8))

    def test_cp13_listar_con_filtros(self):
        s = sistema(); reservar(s, "A-102", "haiden.maza", self.F, time(8), time(9))
        res = listar_reservas(s, recurso="A-101", fecha=self.F)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["solicitante"], "juan.roman")

    def test_cp14_listar_recurso_inexistente(self):
        with self.assertRaises(ErrorDeContrato):
            listar_reservas(sistema(), recurso="X-999")


if __name__ == "__main__":
    unittest.main(verbosity=2)