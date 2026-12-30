"""
Application principale :
Système intelligent d'orientation des ambulances.

Les données routières et les temps de trajet sont fictifs.
Ils servent uniquement à la simulation académique.
"""

from src.graphe import (
    CATEGORIE_BASE,
    CATEGORIE_HOPITAL,
    creer_reseau_ouagadougou
)

from src.simulation import Simulation


def afficher_liste(titre, elements):
    """Affiche une liste numérotée."""
    print(f"\n{titre}")

    for numero, element in enumerate(elements, start=1):
        print(f"{numero}. {element}")


def choisir_element(titre, elements):
    """Permet à l'utilisateur de choisir un élément dans une liste."""

    afficher_liste(titre, elements)

    while True:
        choix = input("\nVotre choix : ").strip()

        try:
            numero = int(choix)

            if 1 <= numero <= len(elements):
                return elements[numero - 1]

            print("Choix invalide. Réessayez.")

        except ValueError:
            print("Veuillez saisir un nombre valide.")


def rechercher_itineraire(simulation):
    """Recherche le trajet le plus rapide entre une base et un hôpital."""

    reseau = simulation.reseau

    bases = reseau.sommets(CATEGORIE_BASE)
    hopitaux = reseau.sommets(CATEGORIE_HOPITAL)

    depart = choisir_element("BASES D'AMBULANCES", bases)

    arrivee = choisir_element("HÔPITAUX DISPONIBLES", hopitaux)

    print("\nCalcul de l'itinéraire en cours...")

    chemin, temps = simulation.itineraire(depart, arrivee)

    print("\n========== RÉSULTAT ==========")

    if chemin is None:
        print("Aucun itinéraire disponible.")
        print(f"Départ : {depart}")
        print(f"Destination : {arrivee}")
    else:
        print(f"Départ : {depart}")
        print(f"Destination : {arrivee}")
        print("\nItinéraire recommandé :")
        print(" → ".join(chemin))
        print(f"\nTemps estimé : {temps} minutes")

    print("==============================")


def simuler_embouteillage(simulation):
    """Simule un embouteillage et recalcule le meilleur itinéraire."""

    reseau = simulation.reseau

    bases = reseau.sommets(CATEGORIE_BASE)
    hopitaux = reseau.sommets(CATEGORIE_HOPITAL)

    depart = choisir_element("BASES D'AMBULANCES", bases)
    arrivee = choisir_element("HÔPITAUX DISPONIBLES", hopitaux)

    chemin_initial, temps_initial = simulation.itineraire(
        depart, arrivee
    )

    if chemin_initial is None:
        print("\nAucun itinéraire initial disponible.")
        return

    print("\nItinéraire initial :")
    print(" → ".join(chemin_initial))
    print(f"Temps initial : {temps_initial} minutes")

    # Récupération des routes sans doublons.
    routes = list(reseau.routes())

    print("\nROUTES DISPONIBLES")

    for numero, (a, b, temps_ab, temps_ba) in enumerate(routes, start=1):

        if temps_ba is not None:
            liaison = f"{a} ↔ {b}"
        else:
            liaison = f"{a} → {b}"

        print(f"{numero}. {liaison} ({temps_ab} min)")

    try:
        choix = int(input("\nChoisissez une route : "))

        if not 1 <= choix <= len(routes):
            print("Choix invalide.")
            return

        facteur = float(
            input("Facteur de congestion (exemple : 2 ou 3) : ")
        )

        a, b, _, _ = routes[choix - 1]

        simulation.embouteiller(a, b, facteur)

        nouveau_chemin, nouveau_temps = simulation.itineraire(
            depart, arrivee
        )

        print("\n========== RÉSULTAT APRÈS CONGESTION ==========")

        if nouveau_chemin is None:
            print("Aucun itinéraire disponible.")

        else:
            print("Nouvel itinéraire :")
            print(" → ".join(nouveau_chemin))

            print(f"Temps initial : {temps_initial} minutes")
            print(f"Nouveau temps : {nouveau_temps} minutes")
            print(f"Différence : {nouveau_temps - temps_initial} minutes")

        print("================================================")

    except ValueError as erreur:
        print(f"Saisie invalide : {erreur}")

    except KeyError as erreur:
        print(f"Erreur : {erreur}")

    reseau = simulation.reseau

    bases = reseau.sommets(CATEGORIE_BASE)
    hopitaux = reseau.sommets(CATEGORIE_HOPITAL)

    depart = choisir_element("BASES D'AMBULANCES", bases)
    arrivee = choisir_element("HÔPITAUX DISPONIBLES", hopitaux)

    chemin_initial, temps_initial = simulation.itineraire(
        depart, arrivee
    )

    if chemin_initial is None:
        print("\nAucun itinéraire initial disponible.")
        return

    print("\nITINÉRAIRE INITIAL")
    print(" → ".join(chemin_initial))
    print(f"Temps initial : {temps_initial} minutes")

    # Récupération des routes encore ouvertes.
    routes = list(reseau.routes())

    if not routes:
        print("\nAucune route ouverte à fermer.")
        return

    print("\nROUTES DISPONIBLES POUR FERMETURE")

    for numero, (a, b, temps_ab, temps_ba) in enumerate(
        routes, start=1
    ):
        if temps_ba is not None:
            liaison = f"{a} ↔ {b}"
        else:
            liaison = f"{a} → {b}"

        print(f"{numero}. {liaison}")

    try:
        choix = int(input("\nChoisissez la route à fermer : "))

        if not 1 <= choix <= len(routes):
            print("Choix invalide.")
            return

        a, b, _, _ = routes[choix - 1]

        simulation.fermer(a, b)

        print(f"\nRoute fermée : {a} - {b}")

        nouveau_chemin, nouveau_temps = simulation.itineraire(
            depart, arrivee
        )

        print("\n========== RÉSULTAT APRÈS FERMETURE ==========")

        if nouveau_chemin is None:
            print("ALERTE : aucun itinéraire disponible !")
            print(f"Destination inaccessible : {arrivee}")

        else:
            print("Nouvel itinéraire :")
            print(" → ".join(nouveau_chemin))
            print(f"Temps initial : {temps_initial} minutes")
            print(f"Nouveau temps : {nouveau_temps} minutes")
            print(
                f"Différence : {nouveau_temps - temps_initial} minutes"
            )

        print("================================================")

    except ValueError:
        print("Veuillez saisir un numéro valide.")

    except KeyError as erreur:
        print(f"Erreur : {erreur}")


def simuler_fermeture(simulation):
    """Ferme une route et recalcule le meilleur itinéraire."""

    reseau = simulation.reseau

    bases = reseau.sommets(CATEGORIE_BASE)
    hopitaux = reseau.sommets(CATEGORIE_HOPITAL)

    depart = choisir_element("BASES D'AMBULANCES", bases)
    arrivee = choisir_element("HÔPITAUX DISPONIBLES", hopitaux)

    chemin_initial, temps_initial = simulation.itineraire(
        depart, arrivee
    )

    if chemin_initial is None:
        print("\nAucun itinéraire initial disponible.")
        return

    print("\nITINÉRAIRE INITIAL")
    print(" → ".join(chemin_initial))
    print(f"Temps initial : {temps_initial} minutes")

    # Récupération des routes encore ouvertes.
    routes = list(reseau.routes())

    if not routes:
        print("\nAucune route ouverte à fermer.")
        return

    print("\nROUTES DISPONIBLES POUR FERMETURE")

    for numero, (a, b, temps_ab, temps_ba) in enumerate(
        routes, start=1
    ):
        if temps_ba is not None:
            liaison = f"{a} ↔ {b}"
        else:
            liaison = f"{a} → {b}"

        print(f"{numero}. {liaison}")

    try:
        choix = int(input("\nChoisissez la route à fermer : "))

        if not 1 <= choix <= len(routes):
            print("Choix invalide.")
            return

        a, b, _, _ = routes[choix - 1]

        simulation.fermer(a, b)

        print(f"\nRoute fermée : {a} - {b}")

        nouveau_chemin, nouveau_temps = simulation.itineraire(
            depart, arrivee
        )

        print("\n========== RÉSULTAT APRÈS FERMETURE ==========")

        if nouveau_chemin is None:
            print("ALERTE : aucun itinéraire disponible !")
            print(f"Destination inaccessible : {arrivee}")

        else:
            print("Nouvel itinéraire :")
            print(" → ".join(nouveau_chemin))
            print(f"Temps initial : {temps_initial} minutes")
            print(f"Nouveau temps : {nouveau_temps} minutes")
            print(
                f"Différence : {nouveau_temps - temps_initial} minutes"
            )

        print("================================================")

    except ValueError:
        print("Veuillez saisir un numéro valide.")

    except KeyError as erreur:
        print(f"Erreur : {erreur}")


def reinitialiser_reseau(simulation):
    """Restaure le réseau routier dans son état initial."""

    confirmation = input(
        "\nVoulez-vous vraiment réinitialiser le réseau ? (o/n) : "
    ).strip().lower()

    if confirmation == "o":
        simulation.reinitialiser()
        print("\nLe réseau a été réinitialisé avec succès.")
        print("Toutes les routes sont ouvertes.")
        print("Les temps de circulation initiaux sont restaurés.")

    elif confirmation == "n":
        print("\nRéinitialisation annulée.")

    else:
        print("\nRéponse invalide. Réinitialisation annulée.")


def afficher_menu():
    """Affiche le menu principal."""

    print("\n" + "=" * 50)
    print("   SYSTÈME INTELLIGENT D'ORIENTATION")
    print("              DES AMBULANCES")
    print("=" * 50)

    print("1. Rechercher le meilleur itinéraire")
    print("2. Afficher le réseau routier")
    print("3. Simuler un embouteillage")
    print("4. Simuler la fermeture d'une route")
    print("5. Réinitialiser le réseau")
    print("0. Quitter")

    print("=" * 50)


def main():
    """Point d'entrée de l'application."""

    reseau = creer_reseau_ouagadougou()
    simulation = Simulation(reseau)

    print("\nBienvenue dans notre système d'orientation des ambulances.")
    print("Attention : les données utilisées sont fictives.")

    while True:

        afficher_menu()

        choix = input("Votre choix : ").strip()

        if choix == "1":
            rechercher_itineraire(simulation)

        elif choix == "2":
            simulation.reseau.afficher()

        elif choix == "3":
            simuler_embouteillage(simulation)

        elif choix == "4":
            simuler_fermeture(simulation)

        elif choix == "5":
            reinitialiser_reseau(simulation)

        elif choix == "0":
            print("\nFermeture de l'application. Au revoir !")
            break

        else:
            print("\nChoix invalide. Veuillez réessayer.")


if __name__ == "__main__":
    main()
