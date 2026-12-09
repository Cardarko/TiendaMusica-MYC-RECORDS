from collections import Counter
from django.test import SimpleTestCase
from .asignacion import asignar_discos


class AsignacionCajasTests(SimpleTestCase):
    def test_existencias_justas(self):
        for _ in range(30):
            resultado = asignar_discos([(1, 2, 2, [1, 2, 3])], {1: 2, 2: 1, 3: 1})
            self.assertIsNotNone(resultado)
            self.assertEqual(Counter(d for _, discos in resultado[1] for d in discos), {1: 2, 2: 1, 3: 1})
            for _, discos in resultado[1]:
                self.assertEqual(len(set(discos)), 2)

    def test_cajas_con_opciones_compartidas(self):
        resultado = asignar_discos([(1, 1, 1, [1, 2]), (2, 1, 1, [1])], {1: 1, 2: 1})
        self.assertEqual(resultado, {1: [(1, [2])], 2: [(1, [1])]})

    def test_inventario_insuficiente(self):
        self.assertIsNone(asignar_discos([(1, 2, 2, [1, 2])], {1: 3, 2: 1}))
