"""
Etude de l'evolution de la population autour d'Auxerre entre 2008 et 2023.

Le programme lit les quatre fichiers CSV, garde uniquement les cinq communes
de l'agglomeration immediate, calcule les evolutions (sur toute la periode et
par periode entre deux recensements), cree trois graphiques et permet de
consulter une commune choisie au clavier.
"""

import csv
import unicodedata
from pathlib import Path

import matplotlib.pyplot as plt


# Path(__file__) pointe vers ce script ; ses fichiers CSV et graphiques sont
# donc cherches/enregistres dans le meme dossier, meme si le script est lance
# depuis un autre repertoire.
DOSSIER = Path(__file__).resolve().parent
# Les quatre annees de recensement disponibles, dans l'ordre chronologique.
ANNEES = (2008, 2016, 2021, 2023)


def trouver_fichier(annee):
    """Cherche le CSV de l'annee, avec ou sans suffixe ajoute au telechargement."""
    for nom in (f"donnees_{annee}.csv", f"donnees_{annee}_1.csv"):
        chemin = DOSSIER / nom
        if chemin.exists():
            return chemin
    # Mieux vaut signaler precisement le fichier absent que continuer avec
    # des donnees incompletes ou afficher une erreur moins explicite plus tard.
    raise FileNotFoundError(
        f"Aucun fichier de donnees pour {annee} dans {DOSSIER} "
        f"(attendu : donnees_{annee}.csv)"
    )


FICHIERS = {annee: trouver_fichier(annee) for annee in ANNEES}

# Codes INSEE complets (departement + commune) des cinq communes de
# l'agglomeration immediate indiquees dans le sujet. Les codes servent de cle
# stable pour retrouver une commune dans les fichiers de chaque recensement.
COMMUNES = {
    "89013": "Appoigny",
    "89024": "Auxerre",
    "89263": "Monéteau",
    "89295": "Perrigny",
    "89346": "Saint-Georges-sur-Baulche",
}

LARGEUR_TABLEAU = 95


def charger_populations():
    """Lit les CSV et conserve la population municipale des cinq communes.

    Le resultat est un dictionnaire indexe par code INSEE puis par annee,
    par exemple : populations["89024"][2008] donne la population d'Auxerre.
    """
    # On prepare une case par commune ; chaque lecture de fichier remplira
    # ensuite la population de cette commune pour l'annee correspondante.
    populations = {code: {} for code in COMMUNES}

    for annee, chemin in FICHIERS.items():
        # Le format des CSV change a partir de 2021 : ce caractere indique
        # a DictReader ou separe les colonnes d'une ligne.
        separateur = "," if annee < 2021 else ";"

        # utf-8-sig accepte aussi les fichiers UTF-8 qui commencent par un BOM,
        # un marqueur invisible qui peut sinon modifier le nom de la premiere colonne.
        with chemin.open(encoding="utf-8-sig", newline="") as fichier:
            # DictReader rend chaque ligne accessible par le nom de sa colonne
            # (ex. ligne["PMUN"]), plutot que par un numero de colonne.
            lecteur = csv.DictReader(fichier, delimiter=separateur)

            # Les noms de colonnes ne sont pas identiques dans toutes les versions
            # des fichiers : on choisit ceux qui correspondent au format de l'annee.
            if annee < 2021:
                colonnes = ("Code département", "Code commune", "Population municipale")
            else:
                colonnes = ("DEP", "COM", "PMUN")

            # Verifier l'entete tout de suite evite une erreur difficile a comprendre
            # au moment ou le programme essaierait d'acceder a une colonne inexistante.
            colonnes_absentes = [nom for nom in colonnes if nom not in (lecteur.fieldnames or [])]
            if colonnes_absentes:
                raise ValueError(
                    f"Colonnes absentes dans {chemin.name} : {', '.join(colonnes_absentes)}"
                )

            for ligne in lecteur:
                if annee < 2021:
                    # En 2008 et 2016, le code INSEE est reparti entre le
                    # departement et la commune. zfill conserve les zeros initiaux.
                    code = ligne["Code département"].zfill(2) + ligne["Code commune"].zfill(3)
                    valeur_population = ligne["Population municipale"]
                else:
                    # En 2021 et 2023, COM contient deja le code INSEE complet.
                    code = ligne["COM"]
                    valeur_population = ligne["PMUN"]

                # On ignore toutes les autres communes du fichier et on garde
                # la population municipale, pas la population totale (PMUN + PCAP).
                if code in COMMUNES:
                    # Les valeurs lues dans un CSV sont du texte : int permet
                    # ensuite les additions et les calculs de variation.
                    populations[code][annee] = int(valeur_population)

    # Verifier que les 5 communes ont bien une valeur pour les 4 annees :
    # sinon les totaux seraient calcules sur un groupe incomplet.
    for code, valeurs in populations.items():
        annees_absentes = [annee for annee in ANNEES if annee not in valeurs]
        if annees_absentes:
            raise ValueError(
                f"Donnees manquantes pour {COMMUNES[code]} : {annees_absentes}"
            )

    return populations


def formater_nombre(nombre):
    """Affiche un nombre avec une espace entre les milliers pour faciliter la lecture."""
    return f"{nombre:,}".replace(",", " ")


def formater_variation(nombre):
    """Affiche une variation signee, pour distinguer visuellement hausse et baisse."""
    return f"{nombre:+,}".replace(",", " ")


def calculer_pourcentage(population_depart, population_arrivee):
    """Calcule la variation en pourcentage par rapport a la population de depart.

    Formule : (population finale - population initiale) / population initiale * 100.
    """
    # Un pourcentage d'evolution par rapport a zero n'est pas defini.
    if population_depart == 0:
        raise ValueError("La population de depart ne peut pas etre egale a zero.")
    return (population_arrivee - population_depart) / population_depart * 100


def calculer_taux_annuel(population_depart, population_arrivee, nb_annees):
    """Calcule le taux annuel moyen compose, utile pour comparer des durees inegales.

    Ce taux donne une variation annuelle constante qui conduirait a la meme
    population finale apres nb_annees. Il ne signifie pas que la population a
    reellement varie ainsi chaque annee.
    """
    return ((population_arrivee / population_depart) ** (1 / nb_annees) - 1) * 100


def calculer_totaux(populations):
    """Additionne, pour chaque annee, les populations des cinq communes."""
    # La somme est faite independamment pour chacune des annees de recensement.
    return {
        annee: sum(valeurs[annee] for valeurs in populations.values())
        for annee in ANNEES
    }


def afficher_bilan(populations):
    """Affiche un tableau des populations et des variations entre 2008 et 2023."""
    totaux = calculer_totaux(populations)

    # Le formatage aligne les colonnes pour rendre le tableau plus lisible dans
    # la console. Les valeurs sont des populations municipales (en habitants).
    print("\nPOPULATION MUNICIPALE DES CINQ COMMUNES")
    print("-" * LARGEUR_TABLEAU)
    print(f"{'Commune':30}", end="")
    for annee in ANNEES:
        print(f"{annee:>9}", end="")
    print(f"{'Variation 08-23':>16}{'Variation %':>13}")
    print("-" * LARGEUR_TABLEAU)

    for code, nom in COMMUNES.items():
        valeurs = populations[code]
        # Difference en nombre d'habitants et variation relative sur l'ensemble
        # de la periode (et non une moyenne annuelle).
        difference = valeurs[2023] - valeurs[2008]
        pourcentage = calculer_pourcentage(valeurs[2008], valeurs[2023])
        print(f"{nom:30}", end="")
        for annee in ANNEES:
            print(f"{formater_nombre(valeurs[annee]):>9}", end="")
        print(f"{formater_variation(difference):>16}{pourcentage:>12.2f} %")

    # On applique le meme calcul au total des cinq communes.
    difference_totale = totaux[2023] - totaux[2008]
    pourcentage_total = calculer_pourcentage(totaux[2008], totaux[2023])
    print("-" * LARGEUR_TABLEAU)
    print("Total agglomeration".ljust(30), end="")
    for annee in ANNEES:
        print(f"{formater_nombre(totaux[annee]):>9}", end="")
    print(f"{formater_variation(difference_totale):>16}{pourcentage_total:>12.2f} %")
    return totaux


def afficher_periodes(populations, totaux):
    """Compare chaque intervalle entre deux recensements successifs."""
    # Exemple : les annees (2008, 2016, 2021, 2023) deviennent
    # les periodes (2008, 2016), (2016, 2021) et (2021, 2023).
    periodes = list(zip(ANNEES[:-1], ANNEES[1:]))

    print("\nEVOLUTION PAR PERIODE (variation en habitants / taux annuel moyen)")
    print("-" * LARGEUR_TABLEAU)
    print(f"{'Commune':30}", end="")
    for debut, fin in periodes:
        print(f"{f'{debut}-{fin}':>21}", end="")
    print()
    print("-" * LARGEUR_TABLEAU)
    

    # Les cinq lignes de communes sont suivies d'une ligne pour l'agglomeration.
    
    lignes = [(nom, populations[code]) for code, nom in COMMUNES.items()]
    lignes.append(("Total agglomeration", totaux))
    for nom, valeurs in lignes:
        print(f"{nom:30}", end="")
        for debut, fin in periodes:
            
            # On affiche le changement en habitants et le taux annuel moyen.
            
            diff = valeurs[fin] - valeurs[debut]
            taux = calculer_taux_annuel(valeurs[debut], valeurs[fin], fin - debut)
            texte = f"{formater_variation(diff)} ({taux:+.2f} %/an)"
            print(f"{texte:>21}", end="")
        print()


def afficher_interpretation(populations, totaux):
    
    
    difference_totale = totaux[2023] - totaux[2008]
    pourcentage_total = calculer_pourcentage(totaux[2008], totaux[2023])

    print("\nINTERPRETATION")

    # Une baisse du total confirme la rumeur pour les cinq communes reunies ;
    # une hausse l'infirme. La conclusion porte sur le groupe et la periode etudies.
    if difference_totale < 0:
        print(
            f"- La rumeur est confirmee sur l'ensemble de la periode : l'agglomeration "
            f"immediate perd {formater_nombre(abs(difference_totale))} habitants "
            f"entre 2008 et 2023 ({pourcentage_total:.2f} %)."
        )
    elif difference_totale > 0:
        print(
            f"- La rumeur est infirmee sur l'ensemble de la periode : l'agglomeration "
            f"gagne {formater_nombre(difference_totale)} habitants "
            f"entre 2008 et 2023 ({pourcentage_total:+.2f} %)."
        )
    else:
        print("- La population totale de l'agglomeration est stable sur la periode.")

    # Le resultat d'Auxerre est calcule a part : la ville-centre peut suivre une
    # tendance differente de celle de l'ensemble de l'agglomeration.
    code_auxerre = "89024"
    variation_auxerre = calculer_pourcentage(
        populations[code_auxerre][2008], populations[code_auxerre][2023]
    )
    print(
        f"- A Auxerre seule, l'evolution est de {variation_auxerre:+.2f} % "
        f"entre 2008 et 2023."
    )

    # Examiner les intervalles separement permet de voir si la tendance globale
    # masque une baisse puis une reprise, ou l'inverse.
    print("- Evolution de l'agglomeration d'un recensement a l'autre :")
    for debut, fin in zip(ANNEES[:-1], ANNEES[1:]):
        diff = totaux[fin] - totaux[debut]
        taux = calculer_taux_annuel(totaux[debut], totaux[fin], fin - debut)
        sens = "baisse" if diff < 0 else "hausse"
        print(f"    {debut}-{fin} : {sens} de {formater_nombre(abs(diff))} habitants ({taux:+.2f} %/an)")

    derniere_diff = totaux[ANNEES[-1]] - totaux[ANNEES[-2]]
    if difference_totale < 0 and derniere_diff > 0:
        print(
            "  -> La baisse est donc a nuancer : elle s'est surtout produite au debut de la "
            "periode, et une legere reprise apparait a la fin (a confirmer, car la derniere "
            "periode ne couvre que 2 ans)."
        )

    # Le bilan global peut cacher des trajectoires opposees : on compte ici les
    # communes en hausse et en baisse sur toute la periode.
    en_baisse = [nom for code, nom in COMMUNES.items()
                 if populations[code][2023] < populations[code][2008]]
    en_hausse = [nom for code, nom in COMMUNES.items()
                 if populations[code][2023] > populations[code][2008]]
    print(f"- Communes en baisse entre 2008 et 2023 : {', '.join(en_baisse) or 'aucune'}.")
    print(f"- Communes en hausse entre 2008 et 2023 : {', '.join(en_hausse) or 'aucune'}.")
    print("  -> L'evolution n'est donc pas identique dans toutes les communes.")


def creer_graphiques(populations, totaux):
    """Cree et enregistre trois graphiques pour visualiser les tendances."""
    annees = list(ANNEES)

    # Graphique 1 : la courbe du total montre la tendance generale du groupe.

    
    plt.figure(figsize=(9, 5))
    plt.plot(annees, [totaux[annee] for annee in annees], marker="o")
    for annee in annees:
        plt.annotate(formater_nombre(totaux[annee]), (annee, totaux[annee]),
                     textcoords="offset points", xytext=(0, 8), ha="center")
    plt.title("Population totale de l'agglomération immédiate d'Auxerre")
    plt.xlabel("Année")
    plt.ylabel("Population municipale (habitants)")
    plt.xticks(annees)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(DOSSIER / "evolution_population_agglomeration.png", dpi=150)

    # Graphique 2 : Auxerre est beaucoup plus peuplee que chacune des autres
    # communes. Deux panneaux avec des echelles distinctes evitent d'ecraser
    # les courbes des petites communes. Les hauteurs ne sont donc pas comparables
    # directement entre les deux panneaux.
    fig, (ax_auxerre, ax_autres) = plt.subplots(
        1, 2, figsize=(12, 5), gridspec_kw={"width_ratios": [1, 1.4]}
    )
    valeurs_auxerre = [populations["89024"][annee] for annee in annees]
    ax_auxerre.plot(annees, valeurs_auxerre, marker="o", color="tab:red")
    for annee, valeur in zip(annees, valeurs_auxerre):
        ax_auxerre.annotate(formater_nombre(valeur), (annee, valeur),
                            textcoords="offset points", xytext=(0, 8), ha="center")
    ax_auxerre.set_title("Auxerre")
    ax_auxerre.set_ylabel("Population municipale (habitants)")

    for code, nom in COMMUNES.items():
        if code != "89024":
            ax_autres.plot(annees, [populations[code][annee] for annee in annees],
                           marker="o", label=nom)
    ax_autres.set_title("Les quatre autres communes")
    ax_autres.legend()

    for ax in (ax_auxerre, ax_autres):
        ax.set_xticks(annees)
        ax.set_xlabel("Année")
        ax.grid(True, alpha=0.3)
    fig.suptitle("Évolution de la population par commune (échelles différentes)")
    fig.tight_layout()
    fig.savefig(DOSSIER / "evolution_population_communes.png", dpi=150)

    # Graphique 3 : l'indice base 100 ramene toutes les communes a une meme
    # reference en 2008. Ex. 105 signifie une population 5 % plus elevee qu'en
    # 2008 ; 95 signifie une population 5 % plus faible. Ce graphique compare
    # les evolutions relatives, pas le nombre d'habitants.
    plt.figure(figsize=(10, 6))
    for code, nom in COMMUNES.items():
        base = populations[code][2008]
        plt.plot(annees, [populations[code][annee] / base * 100 for annee in annees],
                 marker="o", label=nom)
    base_totale = totaux[2008]
    plt.plot(annees, [totaux[annee] / base_totale * 100 for annee in annees],
             marker="o", linestyle="--", color="black", linewidth=2.5,
             label="Agglomération immédiate")
    plt.axhline(100, color="grey", linewidth=1)
    plt.title("Évolution relative de la population (base 100 en 2008)")
    plt.xlabel("Année")
    plt.ylabel("Indice (2008 = 100)")
    plt.xticks(annees)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(DOSSIER / "evolution_base100.png", dpi=150)

    # Affiche les figures a l'ecran. Selon l'environnement graphique, le
    # programme peut attendre la fermeture des fenetres avant de continuer.
    plt.show()


def normaliser_nom(nom):
    """Prepare un nom pour comparer les saisies sans tenir compte des accents."""
    # La decomposition Unicode separe les accents des lettres ; on retire ensuite
    # les signes diacritiques et on ignore la casse ("Monéteau" = "moneteau").
    texte_sans_accents = unicodedata.normalize("NFD", nom)
    return "".join(
        caractere
        for caractere in texte_sans_accents
        if unicodedata.category(caractere) != "Mn"
    ).strip().casefold()


def consulter_commune(populations, nom_saisi=None):
    """Demande ou accepte un nom, puis affiche les donnees de cette commune.

    nom_saisi peut etre fourni directement lors d'un appel depuis un autre code ;
    s'il est omis, la fonction pose la question dans la console.
    """
    if nom_saisi is None:
        choix = ", ".join(COMMUNES.values())
        nom_saisi = input(f"\nCommune a consulter ({choix}) : ")

    # On normalise les deux cotes de la comparaison pour accepter les accents
    # ou les majuscules/minuscules sans changer les noms affiches a l'utilisateur.
    noms_normalises = {normaliser_nom(nom): code for code, nom in COMMUNES.items()}
    code = noms_normalises.get(normaliser_nom(nom_saisi))

    if code is None:
        # Un nom invalide est signale avec la liste des choix autorises.
        print("Commune inconnue. Choisissez parmi : " + ", ".join(COMMUNES.values()))
        return

    nom = COMMUNES[code]
    valeurs = populations[code]
    difference = valeurs[2023] - valeurs[2008]
    pourcentage = calculer_pourcentage(valeurs[2008], valeurs[2023])

    print(f"\nINFORMATIONS POUR {nom.upper()}")
    for annee in ANNEES:
        print(f"  {annee} : {formater_nombre(valeurs[annee])} habitants")
    print(
        f"Evolution 2008-2023 : {formater_variation(difference)} habitants "
        f"({pourcentage:+.2f} %)"
    )


def main():

    # 1. Lire et verifier les CSV.
    populations = charger_populations()
    # 2. Afficher les resultats globaux et les comparaisons entre periodes.
    totaux = afficher_bilan(populations)
    afficher_periodes(populations, totaux)
    afficher_interpretation(populations, totaux)
    # 3. Enregistrer les graphiques et les afficher.
    creer_graphiques(populations, totaux)
    # 4. Terminer en laissant l'utilisateur consulter une commune.
    consulter_commune(populations)

main()