# Text schwärzen Plus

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
- **Lire et chercher dans les fichiers texte :** fenêtre propre, occurrences marquées et comptées
- **Huit langues** d'interface (de, en, fr, es, it, pt, ja, zh)

## Pourquoi c'est sûr avec les PDF

Peindre des rectangles sur le texte paraît correct, mais le texte reste dessous et peut être sélectionné et copié. Cette application réécrit chaque page en image. Le résultat n'est plus interrogeable — c'est le prix de la sécurité, et c'est voulu.

## Limites, dites ouvertement

- Un coup d'œil sur le résultat reste nécessaire : les noms sans adresse ni numéro ne sont pas reconnus avec certitude.
- La version Android n'a pas encore tous les outils de la version bureau.
- Android ne fonctionne que sur des appareils 64 bits (arm64) ; les appareils 32 bits ne sont plus pris en charge.
- La version macOS n'est ni signée ni notariée (pas de compte développeur) — clic droit → Ouvrir au premier démarrage.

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

## Code source et licence

Code source : https://github.com/Suilui1/text-schwaerzen-plus · Licence : voir [LICENSE](LICENSE) · Retour : [issues](https://github.com/Suilui1/text-schwaerzen-plus/issues)
