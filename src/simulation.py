"""Simulation d'embouteillages et de routes fermées sur le réseau routier."""
import math

from src.algorithmes import dijkstra
from src.graphe import BASE_CENTRE, HOPITAL_YALGADO, creer_reseau_ouagadougou


class Simulation:
    """Applique des perturbations à une copie du réseau."""

    def __init__(self, reseau):
        self.reseau = reseau.copie()

    def embouteiller(self, a, b, facteur):
        """Multiplie le temps de référence de la route (dans chaque sens existant)."""
        valide = (isinstance(facteur, (int, float)) and not isinstance(facteur, bool)
                  and 1 <= facteur < math.inf)
        if not valide:
            raise ValueError("Le facteur doit être un nombre fini supérieur ou égal à 1.")
        arcs = [(x, y) for x, y in ((a, b), (b, a)) if self.reseau.a_arc(x, y)]
        if not arcs:
            raise KeyError(f"Route inconnue : {a} - {b}")
        for x, y in arcs:
            self.reseau.modifier_temps(x, y, self.reseau.temps_base(x, y) * facteur)

    def fermer(self, a, b):
        self.reseau.fermer_route(a, b)

    def rouvrir(self, a, b):
        self.reseau.rouvrir_route(a, b)

    def reinitialiser(self):
        self.reseau.reinitialiser()

    def itineraire(self, depart, arrivee):
        """Renvoie (chemin, temps), ou (None, math.inf) sans route possible.

        Pour recalculer en cours de trajet, donner la position actuelle
        de l'ambulance comme départ.
        """
        for sommet in (depart, arrivee):
            if sommet not in self.reseau:
                raise KeyError(f"Sommet inconnu : {sommet}")
        return dijkstra(self.reseau, depart, arrivee)


DIRECTE = ("Place de la Nation", HOPITAL_YALGADO)
CINEASTES = ("Place des Cinéastes", HOPITAL_YALGADO)

# (nom, embouteillages (a, b, facteur), fermetures (a, b))
SCENARIOS = [
    ("Trafic normal", [], []),
    ("Embouteillage Nation-Yalgado", [(*DIRECTE, 3)], []),
    ("Fermeture Nation-Yalgado", [], [DIRECTE]),
    ("Embouteillage + fermeture", [(*DIRECTE, 3)],
     [("Place de la Nation", "Place des Cinéastes")]),
    ("Hôpital isolé", [], [DIRECTE, CINEASTES]),
]


def executer_scenarios():
    """Renvoie une ligne (nom, chemin, temps) par scénario."""
    sim = Simulation(creer_reseau_ouagadougou())
    lignes = []
    for nom, bouchons, fermees in SCENARIOS:
        sim.reinitialiser()
        for bouchon in bouchons:
            sim.embouteiller(*bouchon)
        for route in fermees:
            sim.fermer(*route)
        lignes.append((nom, *sim.itineraire(BASE_CENTRE, HOPITAL_YALGADO)))
    return lignes


def tableau(lignes):
    """Tableau Markdown comparant chaque scénario au trafic normal."""
    chemin_normal, temps_normal = lignes[0][1], lignes[0][2]
    sortie = ["| Scénario | Temps (min) | Écart | Itinéraire | Changé ? |",
              "|---|---|---|---|---|"]
    for nom, chemin, temps in lignes:
        if chemin is None:
            sortie.append(f"| {nom} | impossible | - | aucun | - |")
        else:
            change = "oui" if chemin != chemin_normal else "non"
            sortie.append(f"| {nom} | {temps} | +{temps - temps_normal} "
                          f"| {' → '.join(chemin)} | {change} |")
    return "\n".join(sortie)


if __name__ == "__main__":
    print(tableau(executer_scenarios()))
