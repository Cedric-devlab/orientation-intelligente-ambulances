"""Représentation du réseau routier sous forme de graphe pondéré.

Les sommets représentent des intersections et les arêtes des routes.
Le poids d'une arête est le temps de trajet estimé (en minutes), toujours
positif ou nul afin de garantir le fonctionnement de l'algorithme de Dijkstra.
"""


class Graphe:
    """Graphe pondéré stocké par listes d'adjacence.

    ``adjacence`` associe à chaque sommet un dictionnaire
    ``{voisin: temps_de_trajet}``.
    """

    def __init__(self, oriente=False):
        self.oriente = oriente
        self._adjacence = {}

    @property
    def adjacence(self):
        """Table d'adjacence : ``{sommet: {voisin: poids}}``."""
        return self._adjacence

    def ajouter_sommet(self, sommet):
        """Ajoute une intersection au réseau si elle n'existe pas déjà."""
        self._adjacence.setdefault(sommet, {})

    def ajouter_arete(self, depart, arrivee, temps=1):
        """Ajoute une route entre deux intersections avec son temps de trajet."""
        if temps < 0:
            raise ValueError("Le temps de trajet d'une route doit être non négatif.")
        self.ajouter_sommet(depart)
        self.ajouter_sommet(arrivee)
        self._adjacence[depart][arrivee] = temps
        if not self.oriente:
            self._adjacence[arrivee][depart] = temps

    def supprimer_arete(self, depart, arrivee):
        """Supprime la route reliant ``depart`` à ``arrivee`` si elle existe."""
        self._adjacence.get(depart, {}).pop(arrivee, None)
        if not self.oriente:
            self._adjacence.get(arrivee, {}).pop(depart, None)

    def voisins(self, sommet):
        """Renvoie les voisins accessibles et leurs temps de trajet."""
        return dict(self._adjacence.get(sommet, {}))

    def sommets(self):
        """Renvoie la liste des intersections du réseau."""
        return list(self._adjacence)

    def aretes(self):
        """Génère les routes ``(depart, arrivee, temps)`` du graphe."""
        for depart, voisins in self._adjacence.items():
            for arrivee, temps in voisins.items():
                if self.oriente or depart < arrivee:
                    yield (depart, arrivee, temps)

    def __contains__(self, sommet):
        return sommet in self._adjacence

    def __len__(self):
        return len(self._adjacence)

    def __repr__(self):
        return f"Graphe(oriente={self.oriente}, sommets={len(self._adjacence)})"


def creer_reseau_exemple():
    """Construit un réseau de démonstration avec une intersection isolée (G).

    Temps de trajet en minutes :
        A--B (4), A--C (2), B--D (5), C--B (1), C--D (8),
        C--E (12), D--E (2), D--F (6), E--F (3)
    """
    reseau = Graphe()
    for depart, arrivee, temps in [
        ("A", "B", 4),
        ("A", "C", 2),
        ("B", "D", 5),
        ("C", "B", 1),
        ("C", "D", 8),
        ("C", "E", 12),
        ("D", "E", 2),
        ("D", "F", 6),
        ("E", "F", 3),
    ]:
        reseau.ajouter_arete(depart, arrivee, temps)
    reseau.ajouter_sommet("G")
    return reseau
