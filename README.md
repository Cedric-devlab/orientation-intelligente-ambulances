# Système intelligent d'orientation des ambulances

## 1. Présentation du projet

Ce projet consiste à concevoir et à réaliser un système intelligent d'orientation des ambulances en utilisant la théorie des graphes.

L'objectif est de déterminer le meilleur itinéraire entre une base de départ et un établissement de santé, en tenant compte des temps de déplacement et des perturbations pouvant affecter le réseau routier.

Le système utilise un graphe orienté et pondéré pour représenter le réseau routier. Il intègre notamment l'algorithme de Dijkstra pour rechercher le chemin le plus rapide.

**Important :** ce projet est une simulation académique utilisant des données fictives inspirées de la ville de Ouagadougou. Il ne constitue pas un système de navigation destiné à être utilisé pour de véritables interventions médicales.

## 2. Objectifs

Les principaux objectifs sont :

- Modéliser un réseau routier sous forme de graphe orienté et pondéré.
- Représenter les intersections, les bases d'ambulances et les établissements de santé.
- Calculer le chemin le plus rapide entre deux points.
- Comparer les itinéraires avant et après une perturbation.
- Simuler les embouteillages et les fermetures de routes.
- Recalculer automatiquement un itinéraire lorsqu'une route devient moins praticable ou indisponible.

## 3. Fondements théoriques

Le réseau routier est représenté par un graphe :

**G = (S, A, w)**

où :

- `S` représente l'ensemble des sommets (intersections, bases et hôpitaux).
- `A` représente l'ensemble des arcs (routes).
- `w` représente le poids associé à chaque arc, correspondant au temps de déplacement.

### Algorithmes utilisés

| Algorithme | Utilisation                                                        |
| ---------- | ------------------------------------------------------------------ |
| Dijkstra   | Recherche du chemin le plus rapide selon les temps de déplacement. |
| BFS        | Parcours du graphe en largeur.                                     |
| DFS        | Parcours du graphe en profondeur.                                  |

Les routes à double sens sont représentées par deux arcs opposés. Une route à sens unique est représentée par un seul arc.

## 4. Fonctionnalités

L'application propose un menu interactif en ligne de commande :

| Option | Fonctionnalité                    |
| ------ | --------------------------------- |
| 1      | Rechercher le meilleur itinéraire |
| 2      | Afficher le réseau routier        |
| 3      | Simuler un embouteillage          |
| 4      | Simuler la fermeture d'une route  |
| 5      | Réinitialiser le réseau           |
| 0      | Quitter l'application             |

### Simulation des perturbations

**Embouteillage :** le temps de déplacement d'une route est augmenté à l'aide d'un facteur de congestion. Le système recherche ensuite un nouvel itinéraire.

**Fermeture de route :** une route est rendue indisponible. Le système tente de trouver un autre chemin vers la destination.

**Réinitialisation :** les routes sont rouvertes et les temps de déplacement initiaux sont restaurés.

## 5. Réseau routier simulé

Le réseau d'exemple s'inspire de certains lieux de Ouagadougou.

Il comprend :

- 17 sommets ;
- 24 routes ;
- 45 arcs orientés ;
- 21 routes à double sens ;
- 3 routes à sens unique.

Le sommet Karpala est volontairement isolé afin de permettre de tester les situations dans lesquelles aucun itinéraire n'est disponible.

Les temps de déplacement, les connexions et les perturbations sont fictifs et servent uniquement aux expérimentations.

## 6. Architecture du projet

```
orientation-intelligente-ambulances/
│
├── main.py
├── README.md
├── .gitignore
│
├── src/
│   ├── graphe.py
│   ├── algorithmes.py
│   └── simulation.py
│
├── tests/
│   ├── test_graphe.py
│   ├── test_algorithmes.py
│   └── test_simulation.py
│
├── docs/
│   └── modelisation.md
│
├── rapport/
│   ├── rapport.tex
│   └── sections/
│       └── modelisation.tex
│
└── presentation/
```

### Rôle des principaux fichiers

- `main.py` : point d'entrée de l'application et gestion du menu interactif.
- `src/graphe.py` : création et gestion du graphe routier.
- `src/algorithmes.py` : implémentation de Dijkstra, BFS et DFS.
- `src/simulation.py` : gestion des embouteillages, des fermetures et des scénarios.
- `tests/` : tests automatisés des différents modules.
- `docs/modelisation.md` : documentation de la modélisation du réseau.
- `rapport/` : fichiers sources du rapport académique en LaTeX.
- `presentation/` : dossier destiné aux supports de présentation.

## 7. Technologies utilisées

- **Python** : langage de programmation.
- **Git** : gestion des versions.
- **GitHub** : collaboration et hébergement du code.
- **Pytest** : exécution des tests automatisés.

Le projet utilise principalement les bibliothèques standard de Python. Pytest est nécessaire pour exécuter les tests.

## 8. Installation et exécution

### Prérequis

- Python installé sur la machine.
- Git installé.
- Une connexion Internet pour récupérer le dépôt.

### Cloner le dépôt

```bash
git clone https://github.com/Cedric-devlab/orientation-intelligente-ambulances.git
```

Accéder au dossier :

```bash
cd orientation-intelligente-ambulances
```

Installer Pytest :

```bash
python -m pip install pytest
```

Lancer l'application :

```bash
python main.py
```

## 9. Exécution des tests

Pour exécuter tous les tests :

```bash
python -m pytest -v
```

Pour tester séparément les modules :

```bash
python -m pytest tests/test_graphe.py -v
python -m pytest tests/test_algorithmes.py -v
python -m pytest tests/test_simulation.py -v
```

### Résultats de validation

Lors de la dernière validation sur la branche `develop` :

- **91 tests réussis** ;
- **10 sous-tests réussis** ;
- **0 échec**.

Un avertissement lié au plugin AnyIO de Pytest a été signalé. Il ne correspond pas à un échec des tests de l'application.

## 10. Limites et perspectives

Le projet présente certaines limites :

- Les données du réseau routier sont fictives.
- Les temps de déplacement ne proviennent pas du trafic réel.
- Le système ne dispose pas de géolocalisation.
- L'application fonctionne actuellement dans un terminal.

Des améliorations pourraient être envisagées :

- Ajouter une interface graphique.
- Intégrer une carte interactive de Ouagadougou.
- Utiliser des données géographiques réelles.
- Intégrer des informations de circulation en temps réel.
- Ajouter un système de localisation des ambulances.

## 11. Équipe du projet

Projet réalisé dans le cadre des travaux académiques en théorie des graphes&#x20;

Membres :

- Bèzo Franck Darel Salomon KIENOU
- Ramzi NIKIEMA
- NDJIKI EBOUEM Joël Nathan
- Cédric Kaboré

## 12. Conclusion

Ce projet met en pratique plusieurs notions fondamentales de la théorie des graphes et des algorithmes de parcours et de recherche de chemins.

Il illustre notamment comment l'algorithme de Dijkstra peut être utilisé pour rechercher un itinéraire optimal et comment la simulation de perturbations permet d'étudier l'adaptation d'un réseau routier.
