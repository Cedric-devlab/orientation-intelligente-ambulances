import math
import unittest

from src.graphe import BASE_CENTRE, HOPITAL_YALGADO, ZONE_ISOLEE, creer_reseau_ouagadougou 
from src.simulation import Simulation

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

    def test_saisies_invalides(self):
        with self.assertRaises(ValueError):
            self.sim.embouteiller(NATION, HOPITAL_YALGADO, 0.5)
        with self.assertRaises(KeyError):
            self.sim.fermer(BASE_CENTRE, HOPITAL_YALGADO)
        with self.assertRaises(KeyError):
            self.sim.itineraire("Inconnu", HOPITAL_YALGADO)


if __name__ == "__main__":
    unittest.main()
