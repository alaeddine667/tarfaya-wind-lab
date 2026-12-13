# Laboratoire éolien de Tarfaya

Simulateur interactif de production éolienne développé avec Python, Streamlit, NumPy, Pandas et Plotly.

> **État des données :** l’application fournit une série de vent synthétique clairement identifiée et une turbine de référence illustrative. Elle ne contient aucune mesure météorologique ou donnée d’exploitation réelle de Tarfaya. Remplacez ces entrées par des sources documentées avant toute étude du site.

## Lancement local

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

## Plan initial de développement

1. **Fondations (réalisées) :** séparer les calculs physiques de puissance et de production temporelle de l’interface ; valider les paramètres ; fournir des tests unitaires et des données synthétiques reproductibles.
2. **Tableau de bord d’ingénierie (réalisé) :** afficher la capacité, l’énergie, le facteur de charge et les indicateurs de ressource avec une mention visible de la provenance des données.
3. **Laboratoires du vent et de la physique (réalisés) :** explorer les distributions du vent, la rose des directions, l’ajustement de Weibull, la saisonnalité et la courbe de puissance de référence.
4. **Scénarios « Et si… ? » (réalisés) :** comparer un essai instantané sur une turbine ou un parc et un scénario hypothétique sur la série temporelle synthétique.
5. **Analyse des pertes (réalisée) :** comptabiliser les pertes de disponibilité et électriques. Les pertes de sillage sont exclues tant que la disposition du parc et les données nécessaires au modèle ne sont pas fournies.
6. **Données et analyses avancées (à venir) :** ajouter l’import de séries mesurées vérifiées avec unités, horodatages, provenance et contrôles de qualité ; envisager la prévision uniquement lorsque des mesures d’exploitation sont disponibles.

## Modèle et hypothèses

- La turbine par défaut est une **turbine de référence illustrative de 3 MW** ; cela ne décrit pas le parc de Tarfaya. Les vitesses de démarrage, nominale et de coupure, ainsi que la hauteur du moyeu, sont modifiables dans la barre latérale.
- La courbe de puissance par défaut applique une montée cubique entre les vitesses de démarrage et nominale, un plateau à la puissance nominale jusqu’à la coupure, puis une puissance nulle hors de cette plage. La correction de densité multiplie la puissance sous le régime nominal par `rho / rho_ref`, avec plafonnement à la puissance nominale.
- La masse volumique de l’air est calculée avec l’approximation du gaz parfait `rho = p / (R_d T)`, à partir de la température et de la pression saisies.
- La série de 8 760 heures fournie est synthétique, reproductible et construite avec une variation saisonnière. Les directions et vitesses sont générées pour démontrer l’interface ; elles ne reconstituent pas la météorologie du site.
- Le parc par défaut compte 100 turbines de référence. L’énergie du parc correspond à l’énergie d’une turbine multipliée par le nombre de turbines en service et leur disponibilité, puis par le rendement électrique. Aucun modèle de sillage n’est appliqué.
- Le facteur de charge utilise la puissance installée brute comme dénominateur ; les turbines arrêtées et les pertes réduisent l’énergie produite au numérateur.

## Organisation du projet

```text
app.py                 Navigation Streamlit et présentation
windlab/physics.py     Courbe de turbine et masse volumique de l’air
windlab/production.py  Série synthétique, simulation du parc et indicateurs
windlab/scenarios.py   Calculs de scénarios contrefactuels
tests/                 Tests des modèles physiques et de production
```

## Tests

```bash
python -m unittest discover -s tests -v
```

À entrées identiques, les calculs sont déterministes. L’interface distingue les données synthétiques de démonstration, les scénarios hypothétiques et les éventuelles mesures réelles.
