import csv 
import numpy as np 
from matplotlib import pyplot as plt



communes = []
with open('metadonnees_communes.csv', newline='' ) as csvfile:
    reader = csv.reader(csvfile, delimiter=';')
    for row in reader:
        communes.append(row)

communes = [[communes[i+118][2], communes[i+118][3]] for  i in range(len(communes)-121)]



communes_2008 = []
with open('donnees_2008.csv', newline='') as csvfile:
    reader = csv.reader(csvfile, delimiter=',')  # Séparateur virgule
    for row in reader:
        communes_2008.append(row)
communes_2008 = [[communes_2008[i+1][2] + communes_2008[i+1][5], int(communes_2008[i+1][9])] for i in range(len(communes_2008)-1)]

communes_2016 = []
with open('donnees_2016.csv', newline='',) as csvfile:
    reader = csv.reader(csvfile, delimiter=',')  # Séparateur virgule
    for row in reader:
        communes_2016.append(row)
communes_2016 = [[communes_2016[i+1][2] + communes_2016[i+1][5], int(communes_2016[i+1][9])] for i in range(len(communes_2016)-1)]

communes_2021 = []
with open('donnees_2021.csv', newline='',) as csvfile:
    reader = csv.reader(csvfile, delimiter=';')  # Séparateur point-virgule
    for row in reader:
        communes_2021.append(row)
# En 2021, le code INSEE complet est déjà réuni dans la colonne 2
communes_2021 = [[communes_2021[i+1][2], int(communes_2021[i+1][5])] for i in range(len(communes_2021)-1)]

communes_2023 = []
with open('donnees_2023.csv', newline='',) as csvfile:
    reader = csv.reader(csvfile, delimiter=';')  # Séparateur point-virgule
    for row in reader:
        communes_2023.append(row)
communes_2023 = [[communes_2023[i+1][2] + communes_2023[i+1][5], int(communes_2023[i+1][10])] for i in range(len(communes_2023)-1)]


print(len(communes))
print(len(communes_2008))
print(len(communes_2016))
print(len(communes_2021))
print(len(communes_2023))

C = []
for i in range(len(communes)):
    if communes[i][0].startswith('89'):  # Sécurité pour ne garder que le département 89
        ligne = [communes[i][0], communes[i][1]]
        c = ligne[0]
        
        for j in range(len(communes_2008)):
            if communes_2008[j][0] == c:
                ligne.append(communes_2008[j][1])
        for j in range(len(communes_2016)):
            if communes_2016[j][0] == c:
                ligne.append(communes_2016[j][1])
        for j in range(len(communes_2021)):
            if communes_2021[j][0] == c:
                ligne.append(communes_2021[j][1])
        for j in range(len(communes_2023)):
            if communes_2023[j][0] == c:
                ligne.append(communes_2023[j][1])


# On garde uniquement les communes présentes sur les 4 recensements (len == 6)
        if len(ligne) == 6:
            C.append(ligne)

dates = [2008, 2016, 2021, 2023]

# 4. Extraction des populations demandées dans l'énoncé
A_pop = [0, 0, 0, 0]            # Auxerre seule
agglo_imm_pop = [0, 0, 0, 0]    # Agglomération immédiate
agglo_tot_pop = [0, 0, 0, 0]    # Agglomération totale
yonne_pop = [0, 0, 0, 0]        # Département de l'Yonne entier

liste_agglo_imm = [
    'Appoigny', 'Auxerre', 'Monéteau', 'Perrigny', 'Saint-Georges-sur-Baulche'
]

liste_agglo_tot = [
    'Appoigny', 'Augy', 'Auxerre', 'Bleigny-le-Carreau', 'Branches',
    'Champs-sur-Yonne', 'Charbuy', 'Chevannes', 'Chitry', 'Coulanges-la-Vineuse',
    'Escamps', 'Escolives-Sainte-Camille', 'Gurgy', "Gy-l'Évêque", 'Irancy',
    'Jussy', 'Lindry', 'Monéteau', 'Montigny-la-Resle', 'Perrigny', 'Quenne',
    'Saint-Bris-le-Vineux', 'Saint-Georges-sur-Baulche', 'Vallan', 'Venoy',
    'Villefargeau', 'Villeneuve-Saint-Salves', 'Vincelles', 'Vincelottes'
]


# Fonction pour remplir A_pop, agglo_imm_pop, agglo_tot_pop et yonne_pop
def remplir_populations(C, A_pop, agglo_imm_pop, agglo_tot_pop, yonne_pop):
    for i in range(len(C)):
        nom = C[i][1]
        for k in range(4):
            yonne_pop[k] += C[i][k+2]
            if nom == 'Auxerre':
                A_pop[k] += C[i][k+2]
            if nom in liste_agglo_imm:
                agglo_imm_pop[k] += C[i][k+2]
            if nom in liste_agglo_tot:
                agglo_tot_pop[k] += C[i][k+2]

# Fonction pour récupérer les 10 communes les plus peuplées (en 2023)
def top_10(C):
    C_trie = sorted(C, key=lambda x: x[5], reverse=True)
    return C_trie[:10]

# Fonction pour tracer les graphiques demandés
def tracer_graphiques(dates, A_pop, agglo_imm_pop, agglo_tot_pop, yonne_pop, les_10_plus_grandes):
    # Graphique 1 : Auxerre et ses agglomérations
    plt.figure(figsize=(10, 5))
    plt.plot(dates, A_pop, marker='o', label='Auxerre seule')
    plt.plot(dates, agglo_imm_pop, marker='s', label='Agglomération immédiate')
    plt.plot(dates, agglo_tot_pop, marker='^', label='Agglomération totale')
    plt.title("Évolution de la population d'Auxerre et son agglomération")
    plt.xlabel("Années")
    plt.ylabel("Nombre d'habitants")
    plt.legend()
    plt.grid(True)
    plt.savefig("graphique_auxerre.png")
    plt.show()

    # Graphique 2 : Département de l'Yonne
    plt.figure(figsize=(8, 5))
    plt.plot(dates, yonne_pop, marker='o', color='green', label="Département de l'Yonne (89)")
    plt.title("Évolution de la population totale de l'Yonne")
    plt.xlabel("Années")
    plt.ylabel("Nombre d'habitants")
    plt.legend()
    plt.grid(True)
    plt.savefig("graphique_yonne.png")
    plt.show()

    # Graphique 3 : Top 10 des communes de l'Yonne
    plt.figure(figsize=(10, 6))
    for i in range(len(les_10_plus_grandes)):
        nom_commune = les_10_plus_grandes[i][1]
        pop_commune = les_10_plus_grandes[i][2:6]
        plt.plot(dates, pop_commune, marker='o', label=nom_commune)
    plt.title("Évolution des 10 communes les plus peuplées de l'Yonne")
    plt.xlabel("Années")
    plt.ylabel("Nombre d'habitants")
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("graphique_top10.png")
    plt.show()

# Appel des fonctions
remplir_populations(C, A_pop, agglo_imm_pop, agglo_tot_pop, yonne_pop)

# Total départemental : on additionne toutes les communes du 89 de chaque année,
# y compris celles qui ont fusionné depuis (absentes de C)
liste_annees = [communes_2008, communes_2016, communes_2021, communes_2023]
for k in range(4):
    yonne_pop[k] = sum(c[1] for c in liste_annees[k] if c[0].startswith('89'))
les_10_plus_grandes = top_10(C)

print("Auxerre :", A_pop)
print("Agglo immédiate :", agglo_imm_pop)
print("Agglo totale :", agglo_tot_pop)
print("Yonne :", yonne_pop)
print("Top 10 :", [c[1] for c in les_10_plus_grandes])

tracer_graphiques(dates, A_pop, agglo_imm_pop, agglo_tot_pop, yonne_pop, les_10_plus_grandes)





