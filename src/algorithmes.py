"""Algorithmes de théorie des graphes pour l'orientation des ambulances.

Fournit :
    - ``dijkstra`` : chemin de temps de trajet minimal entre deux intersections ;
    - ``bfs`` : parcours en largeur des intersections accessibles ;
    - ``dfs`` : parcours en profondeur des intersections accessibles ;
    - ``chemin_bfs`` / ``chemin_dfs`` : chemins entre deux intersections.

Les fonctions consomment directement le graphe orienté valué de Franck
(``src.graphe.Graphe``) via ses propriétés ``adjacence`` / ``voisins()`` /
``aretes()`` : seuls les arcs ouverts sont exposés par ce module, donc les
routes fermées sont automatiquement exclues des calculs.
Elles acceptent aussi toute structure d'adjacence usuelle :
    ``{sommet: {voisin: poids}}`` ou ``{sommet: [(voisin, poids), ...]}``
    (un poids absent vaut 1), ou un objet exposant ``adjacence``, ``graphe``,
    ``voisins()``/``sommets()`` ou ``aretes()``.
Les poids sont des temps de trajet en minutes, non négatifs ; un poids
``None`` ou ``math.inf`` représente une route fermée et est ignoré.
"""

import heapq
import math
from collections import deque


def _adjacence(graphe):
    """Normalise l'entrée en une table d'adjacence ``{sommet: voisins}``."""
    if isinstance(graphe, dict):
        return graphe
    if hasattr(graphe, "adjacence") and isinstance(graphe.adjacence, dict):
        return graphe.adjacence
    if hasattr(graphe, "voisins") and hasattr(graphe, "sommets"):
        return {sommet: graphe.voisins(sommet) for sommet in graphe.sommets()}
    if hasattr(graphe, "graphe") and isinstance(graphe.graphe, dict):
        return graphe.graphe
    if hasattr(graphe, "aretes") or hasattr(graphe, "get_aretes"):
        aretes = graphe.aretes() if callable(getattr(graphe, "aretes", None)) else graphe.aretes
        if aretes is None:
            aretes = graphe.get_aretes()
        adjacence = {}
        for arete in aretes:
            depart, arrivee, poids = arete
            adjacence.setdefault(depart, {})[arrivee] = poids
            adjacence.setdefault(arrivee, {})
        sommets = getattr(graphe, "sommets", []) or []
        if callable(sommets):
            sommets = sommets()
        for sommet in sommets:
            adjacence.setdefault(sommet, {})
        return adjacence
    raise TypeError("Graphe non reconnu : fournir un dict ou un objet Graphe.")


def _iter_voisins(adjacence, sommet):
    """Yield ``(voisin, poids)`` pour chaque route ouverte depuis ``sommet``."""
    voisins = adjacence.get(sommet, {})
    elements = voisins.items() if isinstance(voisins, dict) else voisins
    for element in elements:
        if isinstance(voisins, dict):
            voisin, poids = element
        elif isinstance(element, tuple) and len(element) == 2 and isinstance(element[1], (int, float)):
            voisin, poids = element
        else:
            voisin, poids = element, 1
        if poids is None or poids == math.inf:
            continue
        if poids < 0:
            raise ValueError("Dijkstra exige des poids de route non négatifs.")
        yield voisin, poids


def _sommets(adjacence):
    """Ensemble de toutes les intersections, y compris les voisins non déclarés."""
    sommets = set(adjacence)
    for sommet in adjacence:
        for voisin, _ in _iter_voisins(adjacence, sommet):
            sommets.add(voisin)
    return sommets


def _dijkstra_depuis(adjacence, depart):
    """Calcule les distances minimales et les prédécesseurs depuis ``depart``.

    Principe : on maintient une file de priorité (tas) contenant les sommets
    à explorer, classés par distance connue la plus faible. À chaque étape on
    retire le sommet le plus proche, puis on tente de détendre chacune de ses
    arêtes. Comme tous les poids sont positifs ou nuls, la première visite
    d'un sommet fixe définitivement sa distance minimale.
    """
    distances = {depart: 0}
    precedent = {}
    file = [(0, depart)]
    visites = set()

    while file:
        cout, sommet = heapq.heappop(file)
        if sommet in visites:
            continue
        visites.add(sommet)

        for voisin, poids in _iter_voisins(adjacence, sommet):
            nouveau_cout = cout + poids
            if nouveau_cout < distances.get(voisin, math.inf):
                distances[voisin] = nouveau_cout
                precedent[voisin] = sommet
                heapq.heappush(file, (nouveau_cout, voisin))

    return distances, precedent


def _reconstruire_chemin(precedent, depart, arrivee):
    """Remonte la chaîne des prédécesseurs de ``arrivee`` jusqu'à ``depart``."""
    chemin = []
    courant = arrivee
    while courant is not None:
        chemin.append(courant)
        if courant == depart:
            return chemin[::-1]
        courant = precedent.get(courant)
    return None


def dijkstra(graphe, depart, arrivee):
    """Renvoie ``(chemin, temps_total)`` le plus rapide entre deux intersections.

    Retourne ``(None, math.inf)`` si la destination est inaccessible (ou si le
    sommet de départ est absent du graphe).
    """
    adjacence = _adjacence(graphe)
    if depart == arrivee:
        return ([depart], 0) if depart in _sommets(adjacence) else (None, math.inf)

    distances, precedent = _dijkstra_depuis(adjacence, depart)
    if arrivee not in distances:
        return None, math.inf
    return _reconstruire_chemin(precedent, depart, arrivee), distances[arrivee]


def bfs(graphe, depart):
    """Parcours en largeur : renvoie les sommets accessibles par niveaux.

    Une file FIFO explore d'abord tous les voisins directs du sommet de départ,
    puis les voisins de ceux-ci, etc. Retourne une liste vide si ``depart`` est
    absent du graphe.
    """
    adjacence = _adjacence(graphe)
    if depart not in _sommets(adjacence):
        return []

    visites = {depart}
    ordre = [depart]
    file = deque([depart])

    while file:
        sommet = file.popleft()
        for voisin, _ in _iter_voisins(adjacence, sommet):
            if voisin not in visites:
                visites.add(voisin)
                ordre.append(voisin)
                file.append(voisin)

    return ordre


def chemin_bfs(graphe, depart, arrivee):
    """Chemin avec le moins d'interruptions (nombre minimal d'arêtes)."""
    adjacence = _adjacence(graphe)
    if depart not in _sommets(adjacence):
        return None

    precedent = {depart: None}
    file = deque([depart])

    while file:
        sommet = file.popleft()
        if sommet == arrivee:
            return _reconstruire_chemin(precedent, depart, arrivee)
        for voisin, _ in _iter_voisins(adjacence, sommet):
            if voisin not in precedent:
                precedent[voisin] = sommet
                file.append(voisin)

    return None


def dfs(graphe, depart):
    """Parcours en profondeur : renvoie les sommets accessibles dans l'ordre d'exploration.

    Implémenté avec une pile (itération) pour éviter de dépasser la limite de
    récursion sur les grands réseaux. Retourne une liste vide si ``depart`` est
    absent du graphe.
    """
    adjacence = _adjacence(graphe)
    if depart not in _sommets(adjacence):
        return []

    visites = set()
    ordre = []
    pile = [depart]

    while pile:
        sommet = pile.pop()
        if sommet in visites:
            continue
        visites.add(sommet)
        ordre.append(sommet)
        voisins = [voisin for voisin, _ in _iter_voisins(adjacence, sommet)]
        for voisin in reversed(voisins):
            if voisin not in visites:
                pile.append(voisin)

    return ordre


def chemin_dfs(graphe, depart, arrivee):
    """Un chemin quelconque entre ``depart`` et ``arrivee`` par profondeur."""
    adjacence = _adjacence(graphe)
    if depart not in _sommets(adjacence):
        return None

    visites = set()
    precedent = {depart: None}
    pile = [depart]

    while pile:
        sommet = pile.pop()
        if sommet in visites:
            continue
        visites.add(sommet)
        if sommet == arrivee:
            return _reconstruire_chemin(precedent, depart, arrivee)
        voisins = [voisin for voisin, _ in _iter_voisins(adjacence, sommet)]
        for voisin in reversed(voisins):
            if voisin not in precedent:
                precedent[voisin] = sommet
                pile.append(voisin)

    return None


if __name__ == "__main__":
    reseau = {
        "A": {"B": 4, "C": 2},
        "B": {"A": 4, "D": 5},
        "C": {"A": 2, "B": 1, "D": 8, "E": 12},
        "D": {"B": 5, "C": 8, "E": 2, "F": 6},
        "E": {"C": 12, "D": 2, "F": 3},
        "F": {"D": 6, "E": 3},
        "G": {},
    }

    chemin, temps = dijkstra(reseau, "A", "F")
    print(f"Dijkstra A -> F : {chemin} ({temps} min)")
    print("Dijkstra A -> G :", dijkstra(reseau, "A", "G"))

    print("BFS depuis A :", bfs(reseau, "A"))
    print("DFS depuis A :", dfs(reseau, "A"))
    print("BFS A -> F :", chemin_bfs(reseau, "A", "F"))
