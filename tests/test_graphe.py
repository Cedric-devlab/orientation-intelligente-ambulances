"""Tests unitaires de src/graphe.py (unittest, sans dépendance externe).

Exécution depuis la racine du dépôt :
    python -m unittest tests.test_graphe -v
Les distances de référence ont été calculées À LA MAIN (voir commentaires) et
recoupées par une recherche exhaustive indépendante des algorithmes du projet.
"""

import ast
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.graphe import (  # noqa: E402
    BASE_CENTRE,
    BASE_OUEST,
    CATEGORIE_BASE,
    CATEGORIE_HOPITAL,
    CATEGORIE_INTERSECTION,
    HOPITAL_PEDIATRIQUE,
    HOPITAL_TENGANDOGO,
    HOPITAL_YALGADO,
    ZONE_ISOLEE,
    Graphe,
    creer_reseau_exemple,
    creer_reseau_ouagadougou,
)


def temps_minimal_exhaustif(graphe, depart, arrivee):
    """Référence indépendante : énumère tous les chemins simples (petits graphes)."""
    meilleur = [math.inf]

    def explorer(sommet, cout, vus):
        if sommet == arrivee:
            meilleur[0] = min(meilleur[0], cout)
            return
        for voisin, t in graphe.voisins(sommet).items():
            if voisin not in vus:
                explorer(voisin, cout + t, vus | {voisin})

    explorer(depart, 0, {depart})
    return meilleur[0]


def accessibles(graphe, depart):
    """Sommets atteignables depuis ``depart`` (parcours simple, indépendant)."""
    vus, pile = {depart}, [depart]
    while pile:
        for voisin in graphe.voisins(pile.pop()):
            if voisin not in vus:
                vus.add(voisin)
                pile.append(voisin)
    return vus


class TestConstruction(unittest.TestCase):
    def test_graphe_vide(self):
        g = Graphe()
        self.assertEqual(len(g), 0)
        self.assertEqual(g.sommets(), [])
        self.assertEqual(list(g.aretes()), [])
        self.assertEqual(g.adjacence, {})
        self.assertEqual(g.nombre_arcs(), 0)

    def test_ajout_sommet_idempotent_et_categorie(self):
        g = Graphe()
        g.ajouter_sommet("H", CATEGORIE_HOPITAL)
        g.ajouter_sommet("H")  # ne doit pas écraser la catégorie
        self.assertEqual(g.categorie("H"), CATEGORIE_HOPITAL)
        self.assertEqual(g.ordre(), 1)

    def test_categorie_invalide_et_sommet_none(self):
        g = Graphe()
        with self.assertRaises(ValueError):
            g.ajouter_sommet("X", "parking")
        with self.assertRaises(ValueError):
            g.ajouter_sommet(None)

    def test_route_double_sens_cree_deux_arcs(self):
        g = Graphe()
        g.ajouter_route("A", "B", 4)
        self.assertEqual(g.voisins("A"), {"B": 4})
        self.assertEqual(g.voisins("B"), {"A": 4})
        self.assertFalse(g.est_sens_unique("A", "B"))
        self.assertEqual(g.nombre_arcs(), 2)

    def test_route_sens_unique_un_seul_arc(self):
        g = Graphe()
        g.ajouter_route("A", "B", 4, sens_unique=True)
        self.assertEqual(g.voisins("A"), {"B": 4})
        self.assertEqual(g.voisins("B"), {})  # pas de retour possible
        self.assertTrue(g.est_sens_unique("A", "B"))
        self.assertFalse(g.est_sens_unique("B", "A"))
        self.assertEqual(g.nombre_arcs(), 1)

    def test_temps_differents_selon_le_sens(self):
        g = Graphe()
        g.ajouter_route("A", "B", 4, temps_retour=6)
        self.assertEqual(g.temps("A", "B"), 4)
        self.assertEqual(g.temps("B", "A"), 6)
        with self.assertRaises(ValueError):
            g.ajouter_route("C", "D", 4, sens_unique=True, temps_retour=6)

    def test_temps_strictement_positifs(self):
        g = Graphe()
        for mauvais in (0, -1, -0.5, math.inf, -math.inf, math.nan):
            with self.assertRaises(ValueError, msg=repr(mauvais)):
                g.ajouter_route("A", "B", mauvais)
        for mauvais in ("5", None, True, [3]):
            with self.assertRaises(TypeError, msg=repr(mauvais)):
                g.ajouter_route("A", "B", mauvais)
        self.assertEqual(len(g), 0)  # aucun sommet créé par une tentative refusée

    def test_temps_retour_invalide_n_ajoute_rien(self):
        g = Graphe()
        with self.assertRaises(ValueError):
            g.ajouter_route("A", "B", 4, temps_retour=0)
        self.assertEqual(g.nombre_arcs(False), 0)
        self.assertEqual(len(g), 0)

    def test_temps_flottant_accepte(self):
        g = Graphe()
        g.ajouter_route("A", "B", 2.5)
        self.assertEqual(g.temps("A", "B"), 2.5)

    def test_boucle_refusee(self):
        g = Graphe()
        with self.assertRaises(ValueError):
            g.ajouter_route("A", "A", 3)
        with self.assertRaises(ValueError):
            g.ajouter_arc("A", "A", 3)

    def test_doublon_refuse_sans_effet_partiel(self):
        g = Graphe()
        g.ajouter_route("A", "B", 4, sens_unique=True)
        with self.assertRaises(ValueError):
            g.ajouter_route("A", "B", 9)
        with self.assertRaises(ValueError):
            g.ajouter_route("B", "A", 9)  # B-A recouvre l'arc A->B
        self.assertEqual(g.temps("A", "B"), 4)
        self.assertFalse(g.a_arc("B", "A"))  # pas d'arc créé à moitié

    def test_arc_inexistant(self):
        g = Graphe()
        g.ajouter_route("A", "B", 4, sens_unique=True)
        with self.assertRaises(KeyError):
            g.temps("B", "A")
        with self.assertRaises(KeyError):
            g.fermer_route("B", "A")
        with self.assertRaises(KeyError):
            g.successeurs("Z")
        with self.assertRaises(KeyError):
            g.voisins("Z")

    def test_modification_et_suppression(self):
        g = Graphe()
        g.ajouter_route("A", "B", 4)
        g.ajouter_route("B", "C", 2, sens_unique=True)
        g.supprimer_arc("B", "A")
        self.assertTrue(g.a_arc("A", "B"))
        self.assertFalse(g.a_arc("B", "A"))
        with self.assertRaises(KeyError):  # déjà supprimé
            g.supprimer_arc("B", "A")
        g.supprimer_sommet("B")
        self.assertEqual(g.sommets(), ["A", "C"])
        self.assertEqual(g.nombre_arcs(False), 0)
        self.assertEqual(g.voisins("A"), {})

    def test_adjacence_est_une_copie(self):
        g = Graphe()
        g.ajouter_route("A", "B", 4)
        g.adjacence["A"]["Z"] = 1
        g.voisins("A")["Z"] = 1
        self.assertEqual(g.voisins("A"), {"B": 4})


class TestCompatibiliteAlgorithmes(unittest.TestCase):
    """Contrat utilisé par src/algorithmes.py (Ramzi)."""

    def test_oriente_true_donne_des_sens_uniques(self):
        g = Graphe(oriente=True)
        g.ajouter_arete("A", "B", 2)
        self.assertEqual(g.voisins("A"), {"B": 2})
        self.assertEqual(g.voisins("B"), {})

    def test_oriente_false_donne_des_doubles_sens(self):
        g = Graphe()
        g.ajouter_arete("A", "B", 2)
        self.assertEqual(g.voisins("B"), {"A": 2})
        g.supprimer_arete("A", "B")
        self.assertEqual(g.nombre_arcs(False), 0)

    def test_ordre_d_insertion_conserve(self):
        reseau = creer_reseau_exemple()
        self.assertEqual(reseau.sommets(), ["A", "B", "C", "D", "E", "F", "G"])
        self.assertEqual(list(reseau.adjacence["A"]), ["B", "C"])
        self.assertEqual(list(reseau.adjacence["B"]), ["A", "D", "C"])

    def test_adjacence_est_un_dict(self):
        self.assertIsInstance(creer_reseau_exemple().adjacence, dict)


class TestDegres(unittest.TestCase):
    def setUp(self):
        # a<->b, b->c, d isolé
        self.g = Graphe()
        self.g.ajouter_route("a", "b", 1)
        self.g.ajouter_route("b", "c", 1, sens_unique=True)
        self.g.ajouter_sommet("d")

    def test_demi_degres_sont_des_entiers(self):
        g = self.g
        self.assertEqual((g.degre_sortant("b"), g.degre_entrant("b")), (2, 1))
        self.assertEqual((g.degre_sortant("c"), g.degre_entrant("c")), (0, 1))
        self.assertEqual(g.degre("b"), 3)
        self.assertIsInstance(g.degre_sortant("b"), int)  # cardinal, pas un ensemble

    def test_sommet_isole(self):
        self.assertEqual(self.g.degre("d"), 0)

    def test_lemme_des_poignees_de_main_oriente(self):
        for g in (self.g, creer_reseau_exemple(), creer_reseau_ouagadougou()):
            sommets = g.sommets()
            self.assertEqual(sum(g.degre_sortant(s) for s in sommets), g.nombre_arcs())
            self.assertEqual(sum(g.degre_entrant(s) for s in sommets), g.nombre_arcs())
            self.assertEqual(sum(g.degre(s) for s in sommets), 2 * g.nombre_arcs())

    def test_predecesseurs_et_successeurs(self):
        self.assertEqual(self.g.successeurs("b"), {"a": 1, "c": 1})
        self.assertEqual(self.g.predecesseurs("b"), {"a": 1})
        self.assertEqual(self.g.predecesseurs("c"), {"b": 1})


class TestPerturbations(unittest.TestCase):
    def setUp(self):
        self.g = Graphe()
        self.g.ajouter_route("A", "B", 4)
        self.g.ajouter_route("B", "C", 2, sens_unique=True)

    def test_embouteillage_modifie_le_temps_courant_pas_la_base(self):
        self.g.modifier_temps("A", "B", 10)
        self.assertEqual(self.g.temps("A", "B"), 10)
        self.assertEqual(self.g.temps_base("A", "B"), 4)
        self.assertEqual(self.g.temps("B", "A"), 4)  # l'autre sens est intact

    def test_embouteillage_deux_sens(self):
        self.g.modifier_temps("A", "B", 7, deux_sens=True)
        self.assertEqual(self.g.temps("B", "A"), 7)
        with self.assertRaises(KeyError):  # B->C est à sens unique
            self.g.modifier_temps("B", "C", 7, deux_sens=True)
        self.assertEqual(self.g.temps("B", "C"), 2)  # rien modifié

    def test_modifier_temps_valide_la_valeur(self):
        with self.assertRaises(ValueError):
            self.g.modifier_temps("A", "B", 0)
        self.assertEqual(self.g.temps("A", "B"), 4)

    def test_fermeture_retire_les_arcs_des_vues(self):
        self.g.fermer_route("A", "B")
        self.assertEqual(self.g.voisins("A"), {})
        self.assertEqual(self.g.voisins("B"), {"C": 2})
        self.assertNotIn("B", self.g.adjacence["A"])
        self.assertEqual({(a, b) for a, b, _ in self.g.aretes()}, {("B", "C")})
        self.assertEqual(self.g.predecesseurs("A"), {})
        self.assertFalse(self.g.est_ouverte("A", "B"))
        self.assertTrue(self.g.a_arc("A", "B"))  # l'arc existe, il est seulement fermé
        self.assertEqual(self.g.nombre_arcs(), 1)
        self.assertEqual(self.g.nombre_arcs(False), 3)

    def test_fermeture_un_seul_sens(self):
        self.g.fermer_route("A", "B", deux_sens=False)
        self.assertEqual(self.g.voisins("B"), {"A": 4, "C": 2})
        self.assertEqual(self.g.voisins("A"), {})

    def test_fermeture_sens_unique(self):
        self.g.fermer_route("B", "C")  # deux_sens par défaut, mais pas d'arc retour
        self.assertEqual(self.g.voisins("B"), {"A": 4})

    def test_reouverture_restaure_le_temps_courant(self):
        self.g.modifier_temps("A", "B", 9)
        self.g.fermer_route("A", "B")
        self.g.rouvrir_route("A", "B")
        self.assertEqual(self.g.voisins("A"), {"B": 9})

    def test_reinitialiser(self):
        self.g.modifier_temps("A", "B", 9)
        self.g.fermer_route("B", "C")
        self.g.reinitialiser()
        self.assertEqual(self.g.voisins("A"), {"B": 4})
        self.assertEqual(self.g.voisins("B"), {"A": 4, "C": 2})

    def test_copie_independante(self):
        copie = self.g.copie()
        copie.fermer_route("A", "B")
        copie.modifier_temps("B", "C", 50)
        self.assertEqual(self.g.voisins("A"), {"B": 4})
        self.assertEqual(self.g.temps("B", "C"), 2)
        self.assertEqual(copie.categorie("A"), CATEGORIE_INTERSECTION)

    def test_suppression_sommet_nettoie_les_fermetures(self):
        self.g.fermer_route("A", "B")
        self.g.supprimer_sommet("B")
        self.g.ajouter_route("A", "B", 3)  # recréé : doit être ouvert
        self.assertEqual(self.g.voisins("A"), {"B": 3})

    def test_routes(self):
        self.assertEqual(
            sorted(self.g.routes()), [("A", "B", 4, 4), ("B", "C", 2, None)]
        )
        self.g.fermer_route("A", "B", deux_sens=False)
        self.assertIn(("B", "A", 4, None), list(self.g.routes()))


class TestReseauExemple(unittest.TestCase):
    def test_plus_court_chemin_a_la_main(self):
        # A-C-B-D-E-F = 2+1+5+2+3 = 13 ; autres chemins : A-B-D-F = 15,
        # A-B-D-E-F = 14, A-C-D-F = 16.
        self.assertEqual(temps_minimal_exhaustif(creer_reseau_exemple(), "A", "F"), 13)

    def test_sommet_isole(self):
        reseau = creer_reseau_exemple()
        self.assertEqual(reseau.degre("G"), 0)
        self.assertEqual(accessibles(reseau, "A"), {"A", "B", "C", "D", "E", "F"})


class TestReseauOuagadougou(unittest.TestCase):
    def setUp(self):
        self.ville = creer_reseau_ouagadougou()

    def test_taille(self):
        self.assertEqual(self.ville.ordre(), 17)
        self.assertEqual(self.ville.nombre_arcs(), 45)  # 21 x 2 + 3
        self.assertEqual(len(list(self.ville.routes())), 24)

    def test_categories(self):
        self.assertEqual(set(self.ville.sommets(CATEGORIE_BASE)), {BASE_CENTRE, BASE_OUEST})
        self.assertEqual(
            set(self.ville.sommets(CATEGORIE_HOPITAL)),
            {HOPITAL_YALGADO, HOPITAL_TENGANDOGO, HOPITAL_PEDIATRIQUE},
        )
        self.assertEqual(len(self.ville.sommets(CATEGORIE_INTERSECTION)), 12)

    def test_tous_les_temps_strictement_positifs(self):
        for _, _, temps in self.ville.aretes():
            self.assertGreater(temps, 0)

    def test_sens_uniques(self):
        v = self.ville
        sens_uniques = {
            (a, b)
            for a, b, _ in v.aretes()
            if v.est_sens_unique(a, b)
        }
        self.assertEqual(
            sens_uniques,
            {
                ("Place des Nations Unies", "Zogona"),
                ("Place des Cinéastes", "Patte d'Oie"),
                ("Gounghin", "Place de la Nation"),
            },
        )
        # Retour interdit sur les voies à sens unique
        self.assertNotIn("Place des Nations Unies", v.voisins("Zogona"))
        self.assertNotIn("Place des Cinéastes", v.voisins("Patte d'Oie"))
        self.assertNotIn("Gounghin", v.voisins("Place de la Nation"))

    def test_zone_isolee(self):
        self.assertEqual(self.ville.degre(ZONE_ISOLEE), 0)
        self.assertEqual(accessibles(self.ville, BASE_CENTRE) & {ZONE_ISOLEE}, set())

    def test_partie_connectee_fortement_connexe(self):
        # Malgré les sens uniques, depuis tout sommet (sauf l'isolé) on atteint
        # tous les autres : une ambulance ne reste jamais « coincée ».
        autres = set(self.ville.sommets()) - {ZONE_ISOLEE}
        for depart in autres:
            self.assertEqual(accessibles(self.ville, depart), autres, depart)

    def test_distance_base_centre_vers_yalgado(self):
        # Direct via la Place de la Nation : 3 + 6 = 9 ; via les Cinéastes : 3+5+4 = 12.
        self.assertEqual(temps_minimal_exhaustif(self.ville, BASE_CENTRE, HOPITAL_YALGADO), 9)

    def test_asymetrie_due_aux_sens_uniques(self):
        # Base Ouest -> CHU Pédiatrique : Ouest-Gounghin (5) - Nation (9, sens unique)
        #   - Nations Unies (4) - Tanghin (7) - Pédiatrique (4) = 29
        # (l'itinéraire par Zogona, sens unique, coûte 33).
        # Retour : Pédiatrique-Tanghin (4) - Nations Unies (7) - Cinéastes (3)
        #   - Patte d'Oie (7, sens unique) - Base Ouest (4) = 25.
        self.assertEqual(temps_minimal_exhaustif(self.ville, BASE_OUEST, HOPITAL_PEDIATRIQUE), 29)
        self.assertEqual(temps_minimal_exhaustif(self.ville, HOPITAL_PEDIATRIQUE, BASE_OUEST), 25)

    def test_fermeture_force_un_detour(self):
        v = self.ville
        v.fermer_route("Place de la Nation", HOPITAL_YALGADO)
        # Détour : 3 + 5 + 4 = 12 (par les Cinéastes)
        self.assertEqual(temps_minimal_exhaustif(v, BASE_CENTRE, HOPITAL_YALGADO), 12)

    def test_destination_inaccessible(self):
        self.assertEqual(temps_minimal_exhaustif(self.ville, BASE_CENTRE, ZONE_ISOLEE), math.inf)


class TestMessagesErreur(unittest.TestCase):
    """Chaque exception doit porter un message clair (et non une exception vide)."""

    def test_chaque_raise_porte_un_message(self):
        # Garde-fou : détecte un `raise ValueError` écrit sans parenthèse
        # (message séparé de l'exception, donc jamais associé).
        racine = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(racine, "src", "graphe.py"), encoding="utf-8") as f:
            arbre = ast.parse(f.read())
        raises = [n for n in ast.walk(arbre) if isinstance(n, ast.Raise)]
        self.assertGreater(len(raises), 0)
        for noeud in raises:
            self.assertIsInstance(noeud.exc, ast.Call, f"ligne {noeud.lineno} : raise sans appel")
            self.assertTrue(noeud.exc.args, f"ligne {noeud.lineno} : exception sans message")

    def test_messages_des_temps_invalides(self):
        g = Graphe()
        with self.assertRaisesRegex(ValueError, "strictement positif"):
            g.ajouter_route("A", "B", 0)
        with self.assertRaisesRegex(ValueError, "strictement positif"):
            g.ajouter_route("A", "B", -3)
        with self.assertRaisesRegex(TypeError, "nombre réel"):
            g.ajouter_route("A", "B", "5")

    def test_messages_des_routes_invalides(self):
        g = Graphe()
        with self.assertRaisesRegex(ValueError, "Boucle interdite"):
            g.ajouter_route("A", "A", 3)
        g.ajouter_route("A", "B", 3)
        with self.assertRaisesRegex(ValueError, "existe déjà"):
            g.ajouter_route("A", "B", 4)
        with self.assertRaisesRegex(ValueError, "Catégorie inconnue"):
            g.ajouter_sommet("X", "parking")
        with self.assertRaisesRegex(ValueError, "None"):
            g.ajouter_sommet(None)

    def test_messages_des_elements_inexistants(self):
        g = Graphe()
        g.ajouter_route("A", "B", 3, sens_unique=True)
        with self.assertRaisesRegex(KeyError, "Sommet inconnu"):
            g.successeurs("Z")
        with self.assertRaisesRegex(KeyError, "Arc inexistant"):
            g.temps("B", "A")


if __name__ == "__main__":
    unittest.main()
