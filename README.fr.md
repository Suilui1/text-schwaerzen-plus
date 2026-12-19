# Text schwärzen Plus

**Dépôt officiel.** Voici le dépôt d’origine de Text schwärzen Plus, par Suilui1.
La dernière version est [v2.10.105 (17 décembre 2026)](https://github.com/Suilui1/text-schwaerzen-plus/releases/latest).
Les autres copies ou forks peuvent être plus anciens.

[English](README.md) · [Deutsch](README.de.md) · Français · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [日本語](README.ja.md) · [中文](README.zh.md)

Masque le **texte** dans les images, les PDF et les fichiers texte — sous Windows, Linux, macOS et Android.
Tout se fait sur l'appareil : pas de réseau, pas de compte, rien n'est envoyé.
Le nom dit ce qu'elle fait : c'est le *texte* dans l'image qui est masqué, pas l'image.

![Text schwärzen Plus](notizen/bilder/social-preview-1280x640.png)

## Téléchargement

| Système | Fichier |
|---|---|
| Windows | `Text-schwaerzen-Plus-windows-setup.exe` (installateur : menu Démarrer, raccourci, désinstallation) ou `.zip` sans installation |
| macOS | `.pkg` (installe « Text schwärzen Plus.app »), `.dmg` ou `-macos-rechner.zip` |
| Linux | `.deb`, `.tar.gz` ou `-linux-installer.tar.gz` (utilise le Python du système) |
| Android | `.apk` — pas sur le Play Store ; l'appareil demande une fois l'autorisation |

**Toutes les versions :** https://github.com/Suilui1/text-schwaerzen-plus/releases/latest — chaque fichier est produit par un seul chemin de compilation pour les quatre systèmes.

## Ce qu'elle sait faire

- **Ciblé automatiquement :** adresses, téléphones, IBAN, clés, en-têtes, formules de politesse, noms, codes et numéros de client
- **Tout :** chaque ligne de texte reconnue
- **Choix des mots :** les mots reconnus sous forme de liste à cocher ; les mots cochés sont masqués — à leur place exacte dans l'image, page par page dans un PDF
- **Traitement par lots :** plusieurs fichiers en un seul passage — une intensité pour tous, progression fichier par fichier
- **Contrôle :** après le masquage, « Le texte a-t-il vraiment disparu ? » indique si un texte reste lisible
- **Aperçu :** avant le masquage, voir les types que les règles touchent — numéros de téléphone, numéros fiscaux et identifiants de TVA allemands compris
- **Fenêtre de départ :** image, PDF et texte en trois cartes ; « Récemment modifiés » ouvre le fichier dans l'application
- **Infos :** deux liens — code source sur GitHub et julius-k.de
- **Marquage à la main :** rectangle, surlignage, soulignement, barré, ligne, flèche, ellipse, texte, tampon, flou — couleur et épaisseur au choix, objets déplaçables et rotatifs par une poignée
- **Recherche dans un PDF :** trouve un mot sur **toutes** les pages et masque chaque occurrence
- **PDF interrogeable (en option) :** ajoute une couche de texte invisible, si bien que le PDF masqué reste interrogeable — le texte masqué, lui, ne revient pas
- **Lire et chercher dans les fichiers texte :** fenêtre propre, occurrences marquées et comptées
- **Huit langues** d'interface (de, en, fr, es, it, pt, ja, zh)
- **Après l'enregistrement :** le résultat s'ouvre à côté de l'original — avec un bouton **Ouvrir le résultat** et un rappel de le vérifier

## Comparaison avec les alternatives

| Critère | Text schwärzen Plus | Aperçu d'Apple | Acrobat Pro | Éditeurs d'images / en ligne |
|---|---|---|---|---|
| Prix et licence | gratuit, MIT | gratuit (macOS) | 23,99 €/mois | le plus souvent gratuit |
| Détection automatique | OCR et règles : IBAN, adresses, numéros de téléphone, codes | aucune (seulement à la main) | recherche et masquage par motifs | aucune (seulement à la main) |
| PDF entiers et photos | oui, avec une liste de mots à cocher | seulement à la main, page par page | oui, avec OCR | sans reconnaissance de texte |
| Fichiers texte (.txt) | oui, visionneuse dédiée | non | non | non |
| Sécurité (PDF) | élevée : les pages deviennent des images, le texte n'est plus copiable | élevée, mais seulement avec l'outil de masquage | élevée : la couche de texte est supprimée | faible : le texte recouvert reste souvent dessous |
| Plateformes | Windows, Linux, macOS, Android | macOS seulement | Windows, macOS | selon l'outil |

Ce qu'elle fait mieux : elle trouve les mots par OCR et les propose dans une liste à cocher, masque un terme de recherche dans tout un PDF et fonctionne sur quatre systèmes — sans abonnement, sans compte ni réseau. Là où d'autres ont l'avantage : Aperçu et Acrobat ne suppriment que les passages masqués — le reste du texte demeure du vrai texte, interrogeable sans erreurs de reconnaissance. Ici, chaque page devient une image ; sur demande, l'application ajoute une couche de texte invisible issue de la reconnaissance, si bien que le PDF reste interrogeable, mais la couche peut contenir des erreurs de reconnaissance. Et sans compte développeur Apple payant, macOS prévient au premier démarrage.

## Pourquoi c'est sûr avec les PDF

Peindre des rectangles sur le texte paraît correct, mais le texte reste dessous et peut être sélectionné et copié. Cette application réécrit chaque page en image. Le résultat n'est plus interrogeable par défaut — c'est le prix de la sécurité, et c'est voulu. Sur demande, l'application ajoute une couche de texte invisible issue de la reconnaissance ; le PDF reste interrogeable, sans que le texte masqué revienne pour autant.

## Limites, dites ouvertement

- Un coup d'œil sur le résultat reste nécessaire : les noms sans adresse ni numéro ne sont pas reconnus avec certitude.
- La version Android n'a pas encore tous les outils de la version bureau.
- Android ne fonctionne que sur des appareils 64 bits (arm64) ; les appareils 32 bits ne sont plus pris en charge.
- La version macOS n'est ni signée ni notariée (pas de compte développeur) — clic droit → Ouvrir au premier démarrage.
- Le PDF interrogeable dépend de la reconnaissance de texte ; le PDF image sûr reste la valeur par défaut.

## Compiler et tester

```
pip install pillow pymupdf pytesseract
# plus Tesseract avec le fichier de langue allemand (deu.traineddata)
```
Les paquets Windows et Linux contiennent Tesseract ; rien à installer.
Un seul chemin de compilation pour les quatre systèmes : `.github/workflows/bauen.yml`.

## Comment cela a été testé

Chaque contrôle se nomme et échoue bruyamment — aucun ne se contente d'afficher.
- Bureau (macOS, Windows 10, Ubuntu 26.04) : douze séries vertes — chaque bouton, chaque dialogue, recherche PDF sur toutes les pages, visionneuse de texte avec recherche, huit langues, rotation à 100/25/8/7 %, jeux de couleurs, résultats identiques octet par octet et pixel par pixel.
- Android : 14 tests instrumentés (UIAutomator) sur un Galaxy S10 (Android 16) et sur un émulateur — tous verts.

## Structure du projet

| Fichier | Rôle |
|---|---|
| `textschwaerzen/erkennung.py` | reconnaissance de texte avec Tesseract, mot par mot avec sa position |
| `textschwaerzen/regeln.py` | ce qui est masqué (adresses, noms, codes …) |
| `textschwaerzen/masken.py` | remplissage des rectangles |
| `textschwaerzen/pdf.py` | rastérisation des pages PDF et réécriture |
| `textschwaerzen/gui.py` | fenêtres : choix, liste de mots, cadre, progression, vue du texte |
| `textschwaerzen/editor.py` | éditeur de marquage : outils, zoom, rotation, recherche |
| `textschwaerzen/markieren.py` | les marques et leur report dans l'image |
| `textschwaerzen/textdatei.py` | masquage des fichiers texte ligne par ligne |
| `android/` | version Android (Kotlin) |
| `.github/workflows/bauen.yml` | le seul chemin de compilation pour les quatre systèmes |

## Ligne de commande (pour vérifier)

```
python -m textschwaerzen --bild photo.png --modus gezielt
python -m textschwaerzen --pdf contract.pdf --modus alles
python -m textschwaerzen --text minutes.txt --modus alles
```

Le résultat apparaît à côté de l'original et porte le nom `<name>-bearbeitet.<ext>`
(interface allemande ; interface anglaise : `<name>-edited.<ext>`).

## Code source et licence

Code source : https://github.com/Suilui1/text-schwaerzen-plus · Licence : voir [LICENSE](LICENSE) · Retour : [issues](https://github.com/Suilui1/text-schwaerzen-plus/issues)

## Android avec Obtainium

La version Android est jointe à chaque publication sous forme d'**APK**. Si vous ne voulez pas
passer par Google, utilisez [Obtainium](https://github.com/ImranR98/Obtainium) : une application
gratuite qui lit les versions publiées sur GitHub et tient l'application à jour à partir de là.

1. Installez **Obtainium** une fois (APK de ses propres versions).
2. Touchez **+** dans Obtainium et collez cette adresse :
   `https://github.com/Suilui1/text-schwaerzen-plus`
3. Touchez **Ajouter**, installez la version trouvée — c'est fait.

Dès lors, Obtainium signale chaque nouvelle version, la télécharge et l'installe. L'application
est signée avec une clé stable, si bien que la mise à jour se fait sans désinstaller.

**Remarque :** si l'appareil porte encore une très ancienne version d'essai signée avec une autre
clé, il faut la désinstaller **une fois**. Obtainium le dira lors de l'installation.
