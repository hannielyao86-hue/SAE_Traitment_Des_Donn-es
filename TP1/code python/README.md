# Étude de la population autour d'Auxerre

Ce programme étudie l'évolution de la population municipale de cinq communes
près d'Auxerre : Appoigny, Auxerre, Monéteau, Perrigny et
Saint-Georges-sur-Baulche. Il compare les données des années 2008, 2016, 2021
et 2023.

## Utilisation

Placez `TDD.py` et les quatre fichiers CSV dans le même dossier :

- `donnees_2008.csv`
- `donnees_2016.csv`
- `donnees_2021.csv`
- `donnees_2023.csv`

Installez la bibliothèque nécessaire aux graphiques :

```powershell
python -m pip install -r requirements.txt
```

Lancez ensuite le programme depuis ce dossier :

```powershell
python TDD.py
```

Le programme affiche les populations, les variations et une interprétation,
puis crée trois graphiques. Après avoir fermé les fenêtres des graphiques,
entrez le nom d'une commune dans la console pour afficher ses informations.

Les graphiques sont enregistrés dans le même dossier que le script.
