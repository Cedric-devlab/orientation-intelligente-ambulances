# Modélisation du réseau routier (Franck — `src/graphe.py`)

## Choix de modélisation

Le réseau est un **graphe orienté valué** G = (S, A, w) :

- **Sommets S** : intersections, hôpitaux et bases d'ambulances (champ `categorie`).
- **Arcs A ⊂ S × S** : un arc (i, j) = tronçon parcourable de i vers j.
- **Poids w : A → ]0, +∞[** : temps de trajet estimé en **minutes**, strictement positif (vérifié à chaque ajout ou modification).

**Pourquoi orienté ?** Pour gérer les sens uniques. Une route à double sens = deux arcs opposés (i, j) et (j, i), éventuellement de temps différents ; une route à sens unique = un seul arc. Deux arcs de sens opposés ne sont pas des arcs multiples (cours, diapo 12) : le graphe reste un 1-graphe. **Pourquoi sans boucle ?** Une route d'une intersection vers elle-même n'a pas de sens pour un itinéraire, et un doublon d'arc est refusé (on utilise `modifier_temps`).

**Structure de données** : listes d'adjacence sous forme de dictionnaires `{sommet: {voisin: temps}}`. Accès à un arc en O(1), liste des successeurs en O(d⁺(i)), et c'est le format que lit `algorithmes.py`.

**Perturbations (pour `simulation.py`)** : chaque arc garde `temps_base` (référence) et `temps` (courant). Un embouteillage = `modifier_temps` ; une fermeture = `fermer_route`. Un arc fermé disparaît de `adjacence`, `voisins` et `aretes` : aucun algorithme ne peut l'emprunter. `reinitialiser()` annule tout ; `copie()` permet de simuler sans toucher au réseau d'origine.

## Réseau fictif de Ouagadougou

`creer_reseau_ouagadougou()` : 17 sommets = 2 bases + 3 hôpitaux + 12 intersections (dont 11 reliées au réseau et 1 isolée, `Karpala`), 24 routes (21 à double sens, 3 à sens unique), 45 arcs. **Données simulées** : seuls les noms s'inspirent de repères réels ; liaisons, sens et temps sont inventés.

## Hypothèses et limites

- Temps constants par arc (pas de variation horaire) ; un embouteillage est une valeur choisie à la main.
- Pas de géométrie : aucune distance en km (seul le temps est modélisé).
- Pas de capacités ni de croisement avec restrictions de tourner.

## Vérifications faites

- 49 tests (`python -m pytest tests/test_graphe.py -v`) : validation des temps, sens uniques, degrés, lemme des poignées de main (Σd⁺ = Σd⁻ = |A|), fermetures, copies.
- Distances recalculées **à la main** : Base Centre → CHU Yalgado = 9 min ; Base Ouest → CHU Pédiatrique = 29 min ; retour = 25 min (asymétrie due aux sens uniques).
- Les 30 tests de Ramzi (`dijkstra`, `bfs`, `dfs`) passent avec ce `graphe.py` et retrouvent ces valeurs.
