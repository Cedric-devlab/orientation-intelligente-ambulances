import math
import unittest

from src.graphe import BASE_CENTRE, HOPITAL_YALGADO, ZONE_ISOLEE, creer_reseau_ouagadougou
from src.simulation import Simulation, executer_scenarios

NATION = "Place de la Nation"
CINEASTES = "Place des Cinéastes"


class TestSimulation(unittest.TestCase):
    def setUp(self):
        self.original = creer_reseau_ouagadougou()
        self.sim = Simulation(self.original)

    def trajet(self, depart=BASE_CENTRE):
        return self.sim.itineraire(depart, HOPITAL_YALGADO)

    def test_sans_embouteillage(self):
        self.assertEqual(self.trajet(), ([BASE_CENTRE, NATION, HOPITAL_YALGADO], 9))

    def test_avec_embouteillage(self):
        self.sim.embouteiller(NATION, HOPITAL_YALGADO, 3)
        self.assertEqual(self.sim.reseau.temps(NATION, HOPITAL_YALGADO), 18)
        self.assertEqual(self.trajet(),
                         ([BASE_CENTRE, NATION, CINEASTES, HOPITAL_YALGADO], 12))

    def test_route_fermee(self):
        self.sim.fermer(NATION, HOPITAL_YALGADO)
        self.assertFalse(self.sim.reseau.est_ouverte(HOPITAL_YALGADO, NATION))
        self.assertEqual(self.trajet(),
                         ([BASE_CENTRE, NATION, CINEASTES, HOPITAL_YALGADO], 12))

    def test_nouvel_itineraire_en_cours_de_route(self):
        self.sim.fermer(NATION, HOPITAL_YALGADO)
        self.assertEqual(self.trajet(NATION), ([NATION, CINEASTES, HOPITAL_YALGADO], 9))

    def test_destination_inaccessible(self):
        self.sim.fermer(NATION, HOPITAL_YALGADO)
        self.sim.fermer(CINEASTES, HOPITAL_YALGADO)
        self.assertEqual(self.trajet(), (None, math.inf))
        self.assertEqual(self.sim.itineraire(BASE_CENTRE, ZONE_ISOLEE), (None, math.inf))

    def test_sens_unique_embouteille(self):
        self.sim.embouteiller("Place des Nations Unies", "Zogona", 2)
        self.assertEqual(self.sim.reseau.temps("Place des Nations Unies", "Zogona"), 12)
        self.assertFalse(self.sim.reseau.a_arc("Zogona", "Place des Nations Unies"))

    def test_reinitialisation_et_original_intact(self):
        self.sim.embouteiller(NATION, HOPITAL_YALGADO, 3)
        self.sim.fermer(CINEASTES, HOPITAL_YALGADO)
        self.assertEqual(self.original.adjacence, creer_reseau_ouagadougou().adjacence)
        self.sim.reinitialiser()
        self.assertEqual(self.sim.reseau.adjacence, self.original.adjacence)

    def test_graphe_original_intact(self):
        avant = self.original.adjacence
        self.sim.embouteiller(NATION, HOPITAL_YALGADO, 3)
        self.sim.fermer(CINEASTES, HOPITAL_YALGADO)
        self.assertEqual(self.original.adjacence, avant)
        self.assertTrue(self.original.est_ouverte(CINEASTES, HOPITAL_YALGADO))

    def test_reouverture(self):
        normal = self.trajet()
        self.sim.fermer(NATION, HOPITAL_YALGADO)
        self.sim.rouvrir(NATION, HOPITAL_YALGADO)
        self.assertTrue(self.sim.reseau.est_ouverte(NATION, HOPITAL_YALGADO))
        self.assertTrue(self.sim.reseau.est_ouverte(HOPITAL_YALGADO, NATION))
        self.assertEqual(self.trajet(), normal)

    def test_facteurs_invalides(self):
        avant = self.sim.reseau.adjacence
        for facteur in ("3", "abc", None, True, -2, 0, 0.5,
                        math.nan, math.inf, -math.inf):
            with self.subTest(facteur=facteur), self.assertRaises(ValueError):
                self.sim.embouteiller(NATION, HOPITAL_YALGADO, facteur)
        self.assertEqual(self.sim.reseau.adjacence, avant)

    def test_cinq_scenarios(self):
        direct = [BASE_CENTRE, NATION, HOPITAL_YALGADO]
        detour = [BASE_CENTRE, NATION, CINEASTES, HOPITAL_YALGADO]
        long = [BASE_CENTRE, NATION, "Place des Nations Unies",
                CINEASTES, HOPITAL_YALGADO]
        resultats = [(chemin, temps) for _, chemin, temps in executer_scenarios()]
        self.assertEqual(resultats, [(direct, 9), (detour, 12), (detour, 12),
                                     (long, 14), (None, math.inf)])

    def test_saisies_inconnues(self):
        with self.assertRaises(KeyError):
            self.sim.fermer(BASE_CENTRE, HOPITAL_YALGADO)
        with self.assertRaises(KeyError):
            self.sim.itineraire("Inconnu", HOPITAL_YALGADO)


if __name__ == "__main__":
    unittest.main()
