"""Modélisation du réseau routier sous forme de graphe orienté valué.

Modèle mathématique
-------------------
Le réseau est un graphe orienté valué G = (S, A) avec :

* S : ensemble des sommets (intersections, hôpitaux, bases d'ambulances) ;
* A ⊂ S × S : ensemble des arcs ; un arc (i, j) est un tronçon de route
  qu'on peut parcourir de i vers j ;
* w : A → ]0, +∞[ : temps de trajet estimé, en minutes (strictement positif).

Sens des routes
---------------
* Route à double sens entre i et j  → DEUX arcs opposés (i, j) et (j, i).
* Route à sens unique de i vers j   → UN SEUL arc (i, j) ; (j, i) n'existe pas.

Deux arcs de sens opposés ne sont pas des arcs multiples : le graphe reste
un 1-graphe, sans boucle (aucune route ne relie une intersection à elle-même).
Les temps des deux sens d'une route à double sens peuvent différer.

Perturbations
-------------
Chaque arc garde son temps de référence (``temps_base``) et son temps courant
(``temps``). Un embouteillage modifie le temps courant ; une fermeture marque
l'arc comme fermé : il disparaît de ``adjacence``, de ``voisins`` et de
``aretes`` et les algorithmes ne peuvent donc plus l'emprunter. Les degrés
sont calculés sur le réseau courant (arcs ouverts seulement).

Notations du cours : Γ⁺(i) = successeurs (``successeurs``), Γ⁻(i) =
prédécesseurs (``predecesseurs``), d⁺(i) et d⁻(i) = NOMBRES d'arcs sortants
et entrants (des entiers, pas des ensembles).
"""

import math
import numbers

CATEGORIE_INTERSECTION = "intersection"
CATEGORIE_HOPITAL = "hopital"
CATEGORIE_BASE = "base_ambulance"
CATEGORIES = (CATEGORIE_INTERSECTION, CATEGORIE_HOPITAL, CATEGORIE_BASE)


def valider_temps(temps):
    """Vérifie qu'un temps de trajet est un réel fini strictement positif.

    Lève ``TypeError`` si ce n'est pas un nombre réel (les booléens, NaN
    compris, sont refusés) et ``ValueError`` s'il est nul, négatif ou infini.
    """
    if isinstance(temps, bool) or not isinstance(temps, numbers.Real):
        raise TypeError(f"Le temps de trajet doit être un nombre réel, reçu : {temps!r}")
    if not math.isfinite(temps) or temps <= 0:
        raise ValueError(
            f"Le temps de trajet doit être fini et strictement positif, reçu : {temps!r}"
        )
    return temps


class Graphe:
    """Graphe orienté valué représentant un réseau routier.

    Paramètre ``oriente`` : conservé pour la compatibilité avec
    ``algorithmes.py``. Il fixe seulement le comportement par défaut de
    ``ajouter_arete`` / ``supprimer_arete`` (``False`` : route à double sens,
    ``True`` : route à sens unique). La structure interne est toujours un
    graphe orienté. Pour construire un réseau mixte, utiliser
    ``ajouter_route`` ou ``ajouter_arc``.
    """

    def __init__(self, oriente=False):
        self.oriente = oriente
        # _temps[i][j] : temps courant de l'arc (i, j) (ordre d'insertion conservé)
        self._temps = {}
        # _base[i][j] : temps de référence, sans perturbation
        self._base = {}
        # _fermes : ensemble des arcs (i, j) fermés
        self._fermes = set()
        # _categories[s] : type du sommet
        self._categories = {}

    # ------------------------------------------------------------------
    # Sommets
    # ------------------------------------------------------------------
    def ajouter_sommet(self, sommet, categorie=CATEGORIE_INTERSECTION):
        """Ajoute un sommet (idempotent). Une catégorie explicite met à jour
        celle d'un sommet existant ; sinon la catégorie actuelle est conservée."""
        if sommet is None:
            raise ValueError("Un sommet ne peut pas être None.")
        if categorie not in CATEGORIES:
            raise ValueError(f"Catégorie inconnue : {categorie!r} (attendu : {CATEGORIES})")
        if sommet not in self._temps:
            self._temps[sommet] = {}
            self._base[sommet] = {}
            self._categories[sommet] = categorie
        elif categorie != CATEGORIE_INTERSECTION:
            self._categories[sommet] = categorie

    def supprimer_sommet(self, sommet):
        """Supprime un sommet et tous les arcs qui y entrent ou en sortent."""
        self._exiger_sommet(sommet)
        for autre in list(self._temps):
            self._temps[autre].pop(sommet, None)
            self._base[autre].pop(sommet, None)
        del self._temps[sommet], self._base[sommet], self._categories[sommet]
        self._fermes = {(i, j) for (i, j) in self._fermes if sommet not in (i, j)}

    def categorie(self, sommet):
        """Catégorie du sommet : intersection, hopital ou base_ambulance."""
        self._exiger_sommet(sommet)
        return self._categories[sommet]

    def sommets(self, categorie=None):
        """Liste des sommets (dans l'ordre d'ajout), filtrable par catégorie."""
        if categorie is None:
            return list(self._temps)
        return [s for s in self._temps if self._categories[s] == categorie]

    # ------------------------------------------------------------------
    # Arcs et routes : construction
    # ------------------------------------------------------------------
    def ajouter_arc(self, depart, arrivee, temps):
        """Ajoute l'arc (depart, arrivee) : route à sens unique.

        Refuse : temps non strictement positif, boucle, arc déjà présent
        (pour changer un temps, utiliser ``modifier_temps``).
        """
        valider_temps(temps)
        if depart is None or arrivee is None:
            raise ValueError("Un sommet ne peut pas être None.")
        if depart == arrivee:
            raise ValueError(f"Boucle interdite : {depart!r} -> {arrivee!r}")
        if self.a_arc(depart, arrivee):
            raise ValueError(
                f"L'arc {depart!r} -> {arrivee!r} existe déjà ; utiliser modifier_temps."
            )
        self.ajouter_sommet(depart)
        self.ajouter_sommet(arrivee)
        self._temps[depart][arrivee] = temps
        self._base[depart][arrivee] = temps

    def ajouter_route(self, a, b, temps, sens_unique=False, temps_retour=None):
        """Ajoute une route entre ``a`` et ``b``.

        * ``sens_unique=True``  : seul l'arc (a, b) est créé ;
        * ``sens_unique=False`` : arcs (a, b) et (b, a) ; ``temps_retour``
          donne le temps de (b, a) s'il diffère de ``temps``.

        L'opération est atomique : si une validation échoue, rien n'est ajouté.
        """
        if sens_unique and temps_retour is not None:
            raise ValueError("temps_retour n'a pas de sens pour une route à sens unique.")
        valider_temps(temps)
        retour = temps if temps_retour is None else valider_temps(temps_retour)
        if a is not None and b is not None and a != b:
            if self.a_arc(a, b) or (not sens_unique and self.a_arc(b, a)):
                raise ValueError(f"La route {a!r} - {b!r} existe déjà (au moins un sens).")
        self.ajouter_arc(a, b, temps)
        if not sens_unique:
            self.ajouter_arc(b, a, retour)

    def ajouter_arete(self, depart, arrivee, temps=1):
        """Compatibilité ``algorithmes.py`` : route à double sens, ou à sens
        unique si le graphe a été créé avec ``oriente=True``."""
        self.ajouter_route(depart, arrivee, temps, sens_unique=self.oriente)

    # ------------------------------------------------------------------
    # Arcs et routes : suppression
    # ------------------------------------------------------------------
    def supprimer_arc(self, depart, arrivee):
        """Supprime l'arc (depart, arrivee) s'il existe (sans erreur sinon)."""
        if depart in self._temps:
            self._temps[depart].pop(arrivee, None)
            self._base[depart].pop(arrivee, None)
        self._fermes.discard((depart, arrivee))

    def supprimer_arete(self, depart, arrivee):
        """Compatibilité ``algorithmes.py`` : supprime la route (les deux sens
        sauf si le graphe a été créé avec ``oriente=True``)."""
        self.supprimer_arc(depart, arrivee)
        if not self.oriente:
            self.supprimer_arc(arrivee, depart)

    # ------------------------------------------------------------------
    # Perturbations : embouteillages et fermetures
    # ------------------------------------------------------------------
    def modifier_temps(self, depart, arrivee, temps, deux_sens=False):
        """Change le temps COURANT d'un arc (embouteillage, fluidification).

        Le temps de référence n'est pas modifié. Avec ``deux_sens=True``, le
        même temps est appliqué à l'arc inverse (qui doit exister).
        """
        valider_temps(temps)
        self._exiger_arc(depart, arrivee)
        if deux_sens:
            self._exiger_arc(arrivee, depart)
            self._temps[arrivee][depart] = temps
        self._temps[depart][arrivee] = temps

    def fermer_route(self, depart, arrivee, deux_sens=True):
        """Ferme l'arc (depart, arrivee) ; avec ``deux_sens`` (défaut), ferme
        aussi (arrivee, depart) s'il existe. Une route à sens unique n'a
        qu'un arc à fermer."""
        self._exiger_arc(depart, arrivee)
        self._fermes.add((depart, arrivee))
        if deux_sens and self.a_arc(arrivee, depart):
            self._fermes.add((arrivee, depart))

    def rouvrir_route(self, depart, arrivee, deux_sens=True):
        """Rouvre l'arc (depart, arrivee) (et l'inverse avec ``deux_sens``)."""
        self._exiger_arc(depart, arrivee)
        self._fermes.discard((depart, arrivee))
        if deux_sens:
            self._fermes.discard((arrivee, depart))

    def reinitialiser(self):
        """Annule toutes les perturbations : temps de référence, tout ouvert."""
        for depart, voisins in self._base.items():
            self._temps[depart] = dict(voisins)
        self._fermes.clear()

    def copie(self):
        """Copie indépendante (pour simuler sans altérer le réseau d'origine)."""
        autre = Graphe(oriente=self.oriente)
        autre._temps = {s: dict(v) for s, v in self._temps.items()}
        autre._base = {s: dict(v) for s, v in self._base.items()}
        autre._fermes = set(self._fermes)
        autre._categories = dict(self._categories)
        return autre

    # ------------------------------------------------------------------
    # Consultation
    # ------------------------------------------------------------------
    def a_arc(self, depart, arrivee):
        """Vrai si l'arc existe dans le réseau (ouvert ou fermé)."""
        return arrivee in self._temps.get(depart, {})

    def est_ouverte(self, depart, arrivee):
        """Vrai si l'arc existe et n'est pas fermé."""
        return self.a_arc(depart, arrivee) and (depart, arrivee) not in self._fermes

    def temps(self, depart, arrivee):
        """Temps courant de l'arc (même si fermé). ``KeyError`` si absent."""
        self._exiger_arc(depart, arrivee)
        return self._temps[depart][arrivee]

    def temps_base(self, depart, arrivee):
        """Temps de référence de l'arc, hors perturbation."""
        self._exiger_arc(depart, arrivee)
        return self._base[depart][arrivee]

    def est_sens_unique(self, a, b):
        """Vrai si on peut aller de a vers b mais pas de b vers a
        (en tenant compte des arcs existants, fermés ou non)."""
        return self.a_arc(a, b) and not self.a_arc(b, a)

    def successeurs(self, sommet):
        """Γ⁺(i) avec temps : ``{j: temps}`` pour les arcs OUVERTS (i, j)."""
        self._exiger_sommet(sommet)
        return {
            j: t for j, t in self._temps[sommet].items() if (sommet, j) not in self._fermes
        }

    def predecesseurs(self, sommet):
        """Γ⁻(i) avec temps : ``{j: temps de (j, i)}`` pour les arcs OUVERTS."""
        self._exiger_sommet(sommet)
        return {
            j: voisins[sommet]
            for j, voisins in self._temps.items()
            if sommet in voisins and (j, sommet) not in self._fermes
        }

    def voisins(self, sommet):
        """Routes ouvertes qu'on peut emprunter depuis ``sommet`` : ``{j: temps}``.
        Sommet inconnu : dictionnaire vide (comportement attendu par algorithmes.py)."""
        if sommet not in self._temps:
            return {}
        return self.successeurs(sommet)

    def degre_sortant(self, sommet):
        """d⁺(i) : NOMBRE d'arcs ouverts sortant de i."""
        return len(self.successeurs(sommet))

    def degre_entrant(self, sommet):
        """d⁻(i) : NOMBRE d'arcs ouverts entrant en i."""
        return len(self.predecesseurs(sommet))

    def degre(self, sommet):
        """d(i) = d⁺(i) + d⁻(i)."""
        return self.degre_sortant(sommet) + self.degre_entrant(sommet)

    @property
    def adjacence(self):
        """Table d'adjacence du réseau courant : ``{sommet: {voisin: temps}}``
        (arcs ouverts uniquement). C'est une copie : la modifier est sans effet."""
        return {s: self.successeurs(s) for s in self._temps}

    def aretes(self):
        """Génère les arcs ouverts ``(depart, arrivee, temps)``."""
        for depart, voisins in self._temps.items():
            for arrivee, temps in voisins.items():
                if (depart, arrivee) not in self._fermes:
                    yield (depart, arrivee, temps)

    def routes(self):
        """Génère les routes ``(a, b, temps_ab, temps_ba)`` du réseau courant.

        ``temps_ba`` vaut ``None`` pour une route à sens unique. Seuls les arcs
        ouverts sont pris en compte ; chaque route n'apparaît qu'une fois.
        """
        vues = set()
        for depart, arrivee, temps in self.aretes():
            if (arrivee, depart) in vues:
                continue
            vues.add((depart, arrivee))
            retour = self._temps[arrivee].get(depart) if self.est_ouverte(arrivee, depart) else None
            yield (depart, arrivee, temps, retour)

    def ordre(self):
        """Ordre du graphe : nombre de sommets |S|."""
        return len(self._temps)

    def nombre_arcs(self, ouverts_seulement=True):
        """Nombre d'arcs |A| (par défaut : arcs ouverts)."""
        total = sum(len(v) for v in self._temps.values())
        return total - len(self._fermes) if ouverts_seulement else total

    def __contains__(self, sommet):
        return sommet in self._temps

    def __len__(self):
        return len(self._temps)

    def __repr__(self):
        return (
            f"Graphe(sommets={self.ordre()}, arcs={self.nombre_arcs(False)}, "
            f"fermes={len(self._fermes)})"
        )

    def afficher(self):
        """Affiche le réseau courant, un sommet par ligne."""
        for sommet in self._temps:
            routes = ", ".join(f"{j} ({t} min)" for j, t in self.successeurs(sommet).items())
            print(f"[{self._categories[sommet]}] {sommet} -> {routes or '(aucune sortie)'}")

    # ------------------------------------------------------------------
    # Outils internes
    # ------------------------------------------------------------------
    def _exiger_sommet(self, sommet):
        if sommet not in self._temps:
            raise KeyError(f"Sommet inconnu : {sommet!r}")

    def _exiger_arc(self, depart, arrivee):
        if not self.a_arc(depart, arrivee):
            raise KeyError(f"Arc inexistant : {depart!r} -> {arrivee!r}")


# ----------------------------------------------------------------------
# Réseaux d'exemple
# ----------------------------------------------------------------------
def creer_reseau_exemple():
    """Petit réseau de démonstration (6 intersections + une isolée, G).

    Toutes les routes sont à double sens. Temps en minutes :
        A-B (4), A-C (2), B-D (5), C-B (1), C-D (8),
        C-E (12), D-E (2), D-F (6), E-F (3)
    Plus court chemin A -> F (vérifié à la main) :
        A-C-B-D-E-F = 2+1+5+2+3 = 13 minutes.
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


# Bases d'ambulances, hôpitaux : noms inspirés de repères de Ouagadougou.
BASE_CENTRE = "Base Centre"
BASE_OUEST = "Base Ouest"
HOPITAL_YALGADO = "CHU Yalgado"
HOPITAL_TENGANDOGO = "CHU Tengandogo"
HOPITAL_PEDIATRIQUE = "CHU Pédiatrique"
ZONE_ISOLEE = "Karpala"


def creer_reseau_ouagadougou():
    """Réseau routier FICTIF de Ouagadougou (données simulées).

    ATTENTION : seuls les noms de lieux s'inspirent de repères réels. Les
    liaisons, les sens de circulation et TOUS les temps de trajet (minutes)
    sont inventés pour les besoins du projet ; ils ne reflètent pas le réseau
    réel et ne doivent pas être présentés comme des mesures.

    Contenu : 17 sommets = 2 bases d'ambulances, 3 hôpitaux et 12 intersections
    (dont 11 reliées au réseau et 1 isolée, ``Karpala``, sans route). Les 24 routes se
    répartissent en 21 à double sens et 3 à sens unique (marquées ci-dessous),
    soit 21 x 2 + 3 = 45 arcs.
    """
    reseau = Graphe()

    for base in (BASE_CENTRE, BASE_OUEST):
        reseau.ajouter_sommet(base, CATEGORIE_BASE)
    for hopital in (HOPITAL_YALGADO, HOPITAL_TENGANDOGO, HOPITAL_PEDIATRIQUE):
        reseau.ajouter_sommet(hopital, CATEGORIE_HOPITAL)
    reseau.ajouter_sommet(ZONE_ISOLEE)  # sommet isolé : aucune route

    # (a, b, temps, sens_unique) ; sens_unique => seul l'arc a -> b existe
    routes = [
        (BASE_CENTRE, "Place de la Nation", 3, False),
        ("Place de la Nation", "Place des Nations Unies", 4, False),
        ("Place de la Nation", "Place des Cinéastes", 5, False),
        ("Place de la Nation", HOPITAL_YALGADO, 6, False),
        ("Place des Nations Unies", "Place des Cinéastes", 3, False),
        ("Place des Cinéastes", HOPITAL_YALGADO, 4, False),
        ("Place des Nations Unies", "Zogona", 6, True),  # sens unique
        ("Place des Nations Unies", "Tanghin", 7, False),
        ("Place des Cinéastes", "Patte d'Oie", 7, True),  # sens unique
        ("Patte d'Oie", "Gounghin", 6, False),
        ("Patte d'Oie", BASE_OUEST, 4, False),
        ("Gounghin", BASE_OUEST, 5, False),
        ("Gounghin", "Place de la Nation", 9, True),  # sens unique
        ("Gounghin", "Cissin", 5, False),
        ("Cissin", "Pissy", 6, False),
        ("Patte d'Oie", "Pissy", 8, False),
        ("Zogona", "Tanghin", 5, False),
        ("Tanghin", HOPITAL_PEDIATRIQUE, 4, False),
        ("Zogona", "Dassasgho", 7, False),
        ("Dassasgho", HOPITAL_PEDIATRIQUE, 5, False),
        ("Dassasgho", "Ouaga 2000", 10, False),
        ("Ouaga 2000", HOPITAL_TENGANDOGO, 8, False),
        ("Dassasgho", HOPITAL_TENGANDOGO, 9, False),
        ("Pissy", "Ouaga 2000", 12, False),
    ]
    for a, b, temps, sens_unique in routes:
        reseau.ajouter_route(a, b, temps, sens_unique=sens_unique)
    return reseau


if __name__ == "__main__":
    ville = creer_reseau_ouagadougou()
    print(ville)
    ville.afficher()
