# Publier un billet de blog

## Depuis le site GitHub (le plus simple, rien à installer)

1. Va sur https://github.com/IsabHox/IsabHox.github.io et ouvre le dossier `_drafts`.
2. Ouvre `modele-billet.md`, clique sur l'icône **Copy raw file** (deux carrés) pour copier son contenu.
3. Reviens au dossier `_posts`, clique sur **Add file → Create new file**.
4. Nomme le fichier `AAAA-MM-JJ-titre-court.md`, par exemple `2026-12-15-ccn-poster.md`.
   La date dans le nom est la date de publication affichée.
5. Colle le modèle, remplace le titre, les étiquettes, la langue (`en` ou `fr`) et le texte.
6. Clique sur **Commit changes**. Le billet est en ligne une à deux minutes plus tard.

## Ajouter une image

1. Dans le dossier `assets/img/blog`, clique sur **Add file → Upload files** et dépose ton image.
2. Dans le billet, écris `![Description](/assets/img/blog/nom-de-l-image.jpg)`.
3. Pour une vignette dans la liste du blog, enlève le `#` devant `thumbnail-img` dans l'en-tête du billet.

## Écrire en Markdown, l'essentiel

| Tu écris | Ça donne |
|---|---|
| `**gras**` | **gras** |
| `*italique*` | *italique* |
| `[texte](https://lien)` | un lien |
| `## Intertitre` | un intertitre avec la barre orange |
| `- élément` | une liste à puces |

## Garder un brouillon

Un fichier dans `_drafts` n'est jamais publié. Écris-y tes billets en cours, puis déplace-les dans `_posts` quand ils sont prêts.
