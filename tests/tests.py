"""Tests unitaires des algorithmes de graphes (unittest, sans dépendance externe)."""

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.algorithmes import bfs, chemin_bfs, chemin_dfs, dfs, dijkstra
from src.graphe import Graphe, creer_reseau_exemple


class TestDijkstra(unittest.TestCase):
    def setUp(self):
        self.reseau = creer_reseau_exemple()

    def test_chemin_optimal_reseau_exemple(self):
        chemin, temps = dijkstra(self.reseau, "A", "F")
        self.assertEqual(chemin, ["A", "C", "B", "D", "E", "F"])
        self.assertEqual(temps, 13)

    def test_depart_egal_arrivee(self):
        self.assertEqual(dijkstra(self.reseau, "A", "A"), (["A"], 0))

    def test_destination_inaccessible(self):
        self.assertEqual(dijkstra(self.reseau, "A", "G"), (None, math.inf))

    def test_sommet_absent(self):
        self.assertEqual(dijkstra(self.reseau, "Z", "A"), (None, math.inf))
        self.assertEqual(dijkstra(self.reseau, "A", "Z"), (None, math.inf))

    def test_poids_nuls_et_dict_d_adjacence(self):
        graphe = {
            "A": {"B": 0, "C": 5},
            "B": {"C": 2, "D": 10},
            "C": {"D": 1},
            "D": {},
        }
        self.assertEqual(dijkstra(graphe, "A", "D"), (["A", "B", "C", "D"], 3))

    def test_liste_de_tuples_ponderees(self):
        graphe = {"A": [("B", 7), ("C", 3)], "B": [("D", 1)], "C": [("B", 1), ("D", 9)], "D": []}
        self.assertEqual(dijkstra(graphe, "A", "D"), (["A", "C", "B", "D"], 5))

    def test_liste_de_voisins_sans_poids(self):
        graphe = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": []}
        chemin, cout = dijkstra(graphe, "A", "D")
        self.assertIn(chemin, (["A", "B", "D"], ["A", "C", "D"]))
        self.assertEqual(cout, 2)

    def test_graphe_oriente(self):
        graphe = Graphe(oriente=True)
        graphe.ajouter_arete("A", "B", 2)
        graphe.ajouter_arete("B", "C", 3)
        self.assertEqual(dijkstra(graphe, "A", "C"), (["A", "B", "C"], 5))
        self.assertEqual(dijkstra(graphe, "C", "A"), (None, math.inf))

    def test_poids_negatifs_refuses(self):
        with self.assertRaises(ValueError):
            dijkstra({"A": {"B": -1}}, "A", "B")

    def test_suppression_de_route(self):
        self.reseau.supprimer_arete("E", "F")
        self.assertEqual(dijkstra(self.reseau, "A", "F"), (["A", "C", "B", "D", "F"], 14))

    def test_route_fermee_par_poids_infini(self):
        graphe = {"A": {"B": 1, "C": 2}, "B": {"D": 1}, "C": {"D": math.inf}, "D": {}}
        self.assertEqual(dijkstra(graphe, "A", "D"), (["A", "B", "D"], 2))

    def test_graphe_defini_par_aretes(self):
        class GrapheAretes:
            aretes = [("A", "B", 4), ("A", "C", 2), ("C", "F", 9), ("B", "F", 3)]
            sommets = ["A", "B", "C", "F"]

        self.assertEqual(dijkstra(GrapheAretes(), "A", "F"), (["A", "B", "F"], 7))


class TestBFS(unittest.TestCase):
    def test_parcours_reseau_exemple(self):
        ordre = bfs(creer_reseau_exemple(), "A")
        self.assertEqual(ordre[0], "A")
        self.assertEqual(set(ordre), {"A", "B", "C", "D", "E", "F"})
        self.assertEqual(len(ordre), len(set(ordre)))
        self.assertEqual(ordre[:3], ["A", "B", "C"])

    def test_composante_isolee(self):
        self.assertEqual(bfs(creer_reseau_exemple(), "G"), ["G"])

    def test_sommet_absent(self):
        self.assertEqual(bfs({}, "A"), [])

    def test_chemin_avec_le_moins_d_aretes(self):
        graphe = {"A": [("B", 1), ("E", 1)], "B": [("C", 1)], "C": [("D", 1)], "E": [("D", 100)], "D": []}
        self.assertEqual(chemin_bfs(graphe, "A", "D"), ["A", "E", "D"])
        self.assertIsNone(chemin_bfs(graphe, "D", "A"))

    def test_graphe_oriente(self):
        graphe = Graphe(oriente=True)
        graphe.ajouter_arete("A", "B", 4)
        graphe.ajouter_arete("B", "C", 2)
        self.assertEqual(bfs(graphe, "C"), ["C"])
        self.assertEqual(bfs(graphe, "A"), ["A", "B", "C"])


class TestDFS(unittest.TestCase):
    def test_parcours_reseau_exemple(self):
        ordre = dfs(creer_reseau_exemple(), "A")
        self.assertEqual(ordre[0], "A")
        self.assertEqual(set(ordre), {"A", "B", "C", "D", "E", "F"})
        self.assertEqual(len(ordre), len(set(ordre)))
        self.assertEqual(ordre, ["A", "B", "D", "C", "E", "F"])

    def test_composante_isolee(self):
        self.assertEqual(dfs(creer_reseau_exemple(), "G"), ["G"])

    def test_sommet_absent(self):
        self.assertEqual(dfs({}, "A"), [])

    def test_chemin_dfs(self):
        graphe = Graphe(oriente=True)
        graphe.ajouter_arete("A", "B", 1)
        graphe.ajouter_arete("B", "C", 1)
        graphe.ajouter_arete("A", "D", 1)
        self.assertEqual(chemin_dfs(graphe, "A", "C"), ["A", "B", "C"])
        self.assertIsNone(chemin_dfs(graphe, "C", "A"))

    def test_grand_graphe_sans_depassement_de_pile(self):
        n = 3000
        graphe = {i: [i + 1] for i in range(n)}
        graphe[n] = []
        self.assertEqual(len(dfs(graphe, 0)), n + 1)


class TestCoherence(unittest.TestCase):
    def test_bfs_et_dfs_atteignent_les_memes_sommets(self):
        reseau = creer_reseau_exemple()
        for depart in ("A", "B", "C", "D", "E", "F", "G"):
            self.assertEqual(set(bfs(reseau, depart)), set(dfs(reseau, depart)))
            self.assertEqual(len(bfs(reseau, depart)), len(set(bfs(reseau, depart))))

    def test_dijkstra_est_coherent_avec_les_parcours(self):
        reseau = creer_reseau_exemple()
        accessibles = set(bfs(reseau, "A"))
        for arrivee in ("B", "C", "D", "E", "F", "G"):
            chemin, temps = dijkstra(reseau, "A", arrivee)
            if arrivee in accessibles:
                self.assertIsNotNone(chemin)
                self.assertEqual(chemin[0], "A")
                self.assertEqual(chemin[-1], arrivee)
                cout_calcule = sum(
                    reseau.voisins(u)[v] for u, v in zip(chemin, chemin[1:])
                )
                self.assertEqual(cout_calcule, temps)
            else:
                self.assertIsNone(chemin)


if __name__ == "__main__":
    unittest.main()
