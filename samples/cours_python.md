Programmation Python — Chapitre 1 : les fondations du langage

Python est un langage de programmation interprété, de haut niveau et à typage
dynamique, créé par Guido van Rossum. Sa syntaxe claire et lisible en fait un
excellent premier langage, tout en restant très utilisé en science des données,
en développement web, en automatisation et en intelligence artificielle.

## 1. Variables et types de données
Une variable est un nom associé à une valeur stockée en mémoire. Python ne
demande pas de déclarer le type : il est déduit à l'exécution. Les types de base
sont les entiers (int), les nombres flottants (float), les chaînes de caractères
(str) et les booléens (bool). On peut convertir une valeur d'un type à un autre
avec int(), float(), str().

## 2. Structures de contrôle
Les instructions conditionnelles if, elif et else permettent de choisir un
chemin d'exécution selon une condition. Les boucles for parcourent une séquence
(liste, chaîne, range), tandis que les boucles while répètent un bloc tant qu'une
condition est vraie. L'indentation, obligatoire en Python, délimite les blocs.

## 3. Structures de données
Une liste (list) est une collection ordonnée et modifiable. Un tuple est une
collection ordonnée non modifiable. Un dictionnaire (dict) associe des clés à des
valeurs et permet une recherche rapide. Un ensemble (set) stocke des éléments
uniques. Le slicing permet d'extraire des sous-séquences (par exemple liste[1:4]).

## 4. Fonctions
Une fonction se définit avec le mot-clé def. Elle peut recevoir des paramètres
et renvoyer une valeur avec return. Les fonctions favorisent la réutilisation du
code et la lisibilité. Les paramètres peuvent avoir des valeurs par défaut et
être passés par mot-clé.

## 5. Gestion des erreurs
Les exceptions signalent une erreur à l'exécution. Le bloc try/except permet de
capturer une exception et d'y réagir sans arrêter brutalement le programme. Le
bloc finally s'exécute toujours, par exemple pour libérer une ressource.

## 6. Modules et packages
Un module est un fichier Python contenant du code réutilisable. On l'importe avec
import. Un package est un dossier de modules. La bibliothèque standard offre de
nombreux modules (math, datetime, os, json), et pip permet d'installer des
bibliothèques tierces.

Bonnes pratiques : nommer les variables de façon explicite, commenter les parties
complexes, écrire des fonctions courtes, respecter la PEP 8 et tester son code.