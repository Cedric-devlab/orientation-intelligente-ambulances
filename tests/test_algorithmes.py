"""Tests unitaires des algorithmes de graphes (unittest, compatible Pytest).

Les tests de base utilisent des fixtures locales afin de rester exécutables sur
la branche ``feature/algorithmes-ramzi`` (``src/graphe.py`` étant géré par
Franck). Une classe de tests d'intégration s'active automatiquement dès que le
module ``src/graphe.py`` de Franck est présent.
"""

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.algorithmes import bfs, chemin_bfs, chemin_dfs, dfs, dijkstra

try:
    import src.graphe as graphe_franck

    GRAPHE_FRANCK_DISPONIBLE = hasattr(graphe_franck, "creer_reseau_ouagadougou")
except ImportError:
    graphe_franck = None
    GRAPHE_FRANCK_DISPONIBLE = False


def reseau_exemple():
    """Réseau fictif à double sens (temps en minutes) avec un sommet isolé G.

    A-B (4), A-C (2), B-D (5), C-B (1), C-D (8), C-E (12),
    D-E (2), D-F (6), E-F (3). Plus court A -> F : A-C-B-D-E-F = 13 min.
    """
    aretes = [
        ("A", "B", 4), ("A", "C", 2), ("B", "D", 5), ("C", "B", 1),
        ("C", "D", 8), ("C", "E", 12), ("D", "E", 2), ("D", "F", 6),
        ("E", "F", 3),
    ]
    graphe = {"G": {}}
    for depart, arrivee, temps in aretes:
        graphe.setdefault(depart, {})[arrivee] = temps
        graphe.setdefault(arrivee, {})[depart] = temps
    return graphe


class TestDijkstra(unittest.TestCase):
    def setUp(self):
        self.reseau = reseau_exemple()

    def test_trajet_simple(self):
        self.assertEqual(dijkstra(self.reseau, "A", "C"), (["A", "C"], 2))

    def test_plusieurs_possibilites_et_cout_minimal(self):
        self.assertEqual(dijkstra(self.reseau, "A", "F"), (["A", "C", "B", "D", "E", "F"], 13))
        self.assertEqual(dijkstra(self.reseau, "A", "D"), (["A", "C", "B", "D"], 8))

    def test_depart_egal_arrivee(self):
        self.assertEqual(dijkstra(self.reseau, "A", "A"), (["A"], 0))

    def test_destination_inaccessible(self):
        self.assertEqual(dijkstra(self.reseau, "A", "G"), (None, math.inf))

    def test_sommet_absent(self):
        self.assertEqual(dijkstra(self.reseau, "Z", "A"), (None, math.inf))
        self.assertEqual(dijkstra(self.reseau, "A", "Z"), (None, math.inf))

    def test_graphe_plusieurs_sommets_avec_sens_uniques(self):
        graphe = {
            "Base": {"N1": 3, "N2": 10},
            "N1": {"N2": 2, "N3": 12},
            "N2": {"N4": 4},
            "N3": {"Hopital": 1},
            "N4": {"Hopital": 6},
            "Hopital": {},
            "Isole": {},
        }
        self.assertEqual(dijkstra(graphe, "Base", "Hopital"), (["Base", "N1", "N2", "N4", "Hopital"], 15))
        self.assertEqual(dijkstra(graphe, "Hopital", "Base"), (None, math.inf))
        self.assertEqual(dijkstra(graphe, "Base", "Isole"), (None, math.inf))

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

    def test_poids_negatifs_refuses(self):
        with self.assertRaises(ValueError):
            dijkstra({"A": {"B": -1}}, "A", "B")

    def test_route_fermee_none_ou_infinie(self):
        graphe = {"A": {"B": 1, "C": 2}, "B": {"D": 1}, "C": {"D": math.inf}, "D": {}}
        self.assertEqual(dijkstra(graphe, "A", "D"), (["A", "B", "D"], 2))
        graphe["C"]["D"] = None
        self.assertEqual(dijkstra(graphe, "A", "D"), (["A", "B", "D"], 2))

    def test_graphe_defini_par_liste_d_aretes(self):
        class GrapheAretes:
            aretes = [("A", "B", 4), ("A", "C", 2), ("C", "F", 9), ("B", "F", 3)]
            sommets = ["A", "B", "C", "F"]

        self.assertEqual(dijkstra(GrapheAretes(), "A", "F"), (["A", "B", "F"], 7))

    def test_embouteillage_provoque_un_nouvel_itineraire(self):
        self.reseau["A"]["C"] = 20
        self.reseau["C"]["A"] = 20
        chemin, temps = dijkstra(self.reseau, "A", "F")
        self.assertEqual(chemin, ["A", "B", "D", "E", "F"])
        self.assertEqual(temps, 14)

    def test_route_fermee_provoque_un_nouvel_itineraire(self):
        del self.reseau["E"]["F"]
        del self.reseau["F"]["E"]
        self.assertEqual(dijkstra(self.reseau, "A", "F"), (["A", "C", "B", "D", "F"], 14))


class TestBFS(unittest.TestCase):
    def test_parcours_reseau_exemple(self):
        ordre = bfs(reseau_exemple(), "A")
        self.assertEqual(ordre, ["A", "B", "C", "D", "E", "F"])
        self.assertEqual(len(ordre), len(set(ordre)))

    def test_sommet_isole(self):
        self.assertEqual(bfs(reseau_exemple(), "G"), ["G"])

    def test_sommet_absent(self):
        self.assertEqual(bfs({}, "A"), [])

    def test_chemin_avec_le_moins_d_aretes(self):
        graphe = {"A": [("B", 1), ("E", 1)], "B": [("C", 1)], "C": [("D", 1)], "E": [("D", 100)], "D": []}
        self.assertEqual(chemin_bfs(graphe, "A", "D"), ["A", "E", "D"])
        self.assertIsNone(chemin_bfs(graphe, "D", "A"))

    def test_graphe_oriente(self):
        graphe = {"A": {"B": 4}, "B": {"C": 2}, "C": {}}
        self.assertEqual(bfs(graphe, "A"), ["A", "B", "C"])
        self.assertEqual(bfs(graphe, "C"), ["C"])


class TestDFS(unittest.TestCase):
    def test_parcours_reseau_exemple(self):
        ordre = dfs(reseau_exemple(), "A")
        self.assertEqual(ordre, ["A", "B", "D", "C", "E", "F"])
        self.assertEqual(len(ordre), len(set(ordre)))

    def test_sommet_isole(self):
        self.assertEqual(dfs(reseau_exemple(), "G"), ["G"])

    def test_sommet_absent(self):
        self.assertEqual(dfs({}, "A"), [])

    def test_chemin_dfs(self):
        graphe = {"A": ["B", "D"], "B": ["C"], "C": [], "D": []}
        self.assertEqual(chemin_dfs(graphe, "A", "C"), ["A", "B", "C"])
        self.assertIsNone(chemin_dfs(graphe, "C", "A"))

    def test_grand_graphe_sans_depassement_de_pile(self):
        n = 3000
        graphe = {i: [i + 1] for i in range(n)}
        graphe[n] = []
        self.assertEqual(len(dfs(graphe, 0)), n + 1)


class TestCoherence(unittest.TestCase):
    def test_bfs_et_dfs_atteignent_les_memes_sommets(self):
        reseau = reseau_exemple()
        for depart in ("A", "B", "C", "D", "E", "F", "G"):
            self.assertEqual(set(bfs(reseau, depart)), set(dfs(reseau, depart)))
            self.assertEqual(len(bfs(reseau, depart)), len(set(bfs(reseau, depart))))

    def test_dijkstra_est_coherent_avec_les_parcours(self):
        reseau = reseau_exemple()
        accessibles = set(bfs(reseau, "A"))
        for arrivee in ("B", "C", "D", "E", "F", "G"):
            chemin, temps = dijkstra(reseau, "A", arrivee)
            if arrivee in accessibles:
                self.assertEqual(chemin[0], "A")
                self.assertEqual(chemin[-1], arrivee)
                cout_calcule = sum(reseau[u][v] for u, v in zip(chemin, chemin[1:]))
                self.assertEqual(cout_calcule, temps)
            else:
                self.assertIsNone(chemin)


@unittest.skipUnless(GRAPHE_FRANCK_DISPONIBLE, "src/graphe.py (Franck) absent de cette branche")
class TestCompatibiliteGrapheFranck(unittest.TestCase):
    """Vérifie l'intégration avec le graphe orienté valué de Franck."""

    def test_reseau_exemple(self):
        reseau = graphe_franck.creer_reseau_exemple()
        self.assertEqual(dijkstra(reseau, "A", "F"), (["A", "C", "B", "D", "E", "F"], 13))
        self.assertEqual(dijkstra(reseau, "A", "G"), (None, math.inf))
        self.assertEqual(bfs(reseau, "A"), ["A", "B", "C", "D", "E", "F"])
        self.assertEqual(dfs(reseau, "A"), ["A", "B", "D", "C", "E", "F"])

    def test_reseau_ouagadougou_distances_de_reference(self):
        ville = graphe_franck.creer_reseau_ouagadougou()
        self.assertEqual(
            dijkstra(ville, graphe_franck.BASE_CENTRE, graphe_franck.HOPITAL_YALGADO),
            (["Base Centre", "Place de la Nation", "CHU Yalgado"], 9),
        )
        self.assertEqual(
            dijkstra(ville, graphe_franck.BASE_OUEST, graphe_franck.HOPITAL_PEDIATRIQUE)[1], 29
        )
        self.assertEqual(
            dijkstra(ville, graphe_franck.HOPITAL_PEDIATRIQUE, graphe_franck.BASE_OUEST)[1], 25
        )

    def test_bfs_dfs_et_destination_inaccessible_sur_ouagadougou(self):
        ville = graphe_franck.creer_reseau_ouagadougou()
        accessibles = bfs(ville, graphe_franck.BASE_CENTRE)
        self.assertEqual(len(accessibles), 16)
        self.assertEqual(set(accessibles), set(dfs(ville, graphe_franck.BASE_CENTRE)))
        self.assertEqual(dijkstra(ville, graphe_franck.BASE_CENTRE, graphe_franck.ZONE_ISOLEE), (None, math.inf))

    def test_embouteillage_fermeture_et_reinitialisation(self):
        ville = graphe_franck.creer_reseau_ouagadougou()
        avant = dijkstra(ville, graphe_franck.BASE_CENTRE, graphe_franck.HOPITAL_YALGADO)
        self.assertEqual(avant[1], 9)

        simulee = ville.copie()
        simulee.modifier_temps("Place de la Nation", graphe_franck.HOPITAL_YALGADO, 30)
        apres_jam = dijkstra(simulee, graphe_franck.BASE_CENTRE, graphe_franck.HOPITAL_YALGADO)
        self.assertNotEqual(apres_jam[0], avant[0])
        self.assertLess(apres_jam[1], 30)

        simulee.fermer_route("Place de la Nation", "Place des Cinéastes")
        chemin, _ = dijkstra(simulee, graphe_franck.BASE_CENTRE, graphe_franck.HOPITAL_YALGADO)
        for u, v in zip(chemin, chemin[1:]):
            self.assertTrue(simulee.est_ouverte(u, v))

        simulee.reinitialiser()
        self.assertEqual(
            dijkstra(simulee, graphe_franck.BASE_CENTRE, graphe_franck.HOPITAL_YALGADO), avant
        )


if __name__ == "__main__":
    unittest.main()
