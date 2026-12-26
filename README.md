<div align="center">

<a href="https://tutodecode.org"><img src="docs/images/banniere.jpg" width="100%" alt="TDC Studio : Écris tes propres cours au format .tdc"></a>

<h1>TUTODECODE / TDC Studio</h1>

<p><strong>Apprendre. Construire. Comprendre.</strong></p>

<p>Éditeur et outils libres pour écrire des cours et des questionnaires au format <code>.tdc</code> (TUTODECODE Script), puis les ouvrir dans <a href="https://github.com/TUTODECODE-FR/T2DECODE">T2DECODE</a>.</p>

<p>
<a href="https://github.com/TUTODECODE-FR/tdc-sdk/releases/latest"><img src="https://img.shields.io/github/v/release/TUTODECODE-FR/tdc-sdk?style=flat-square&labelColor=000000&color=F5EBDA" alt="Dernière version"></a>
<a href="LICENSE"><img src="https://img.shields.io/github/license/TUTODECODE-FR/tdc-sdk?style=flat-square&labelColor=000000&color=F5EBDA" alt="Licence"></a>
</p>

<p>
<a href="https://tutodecode.org">tutodecode.org</a> ·
<a href="https://tutodecode.org/projets/tdc-studio/">TDC Studio</a> ·
<a href="https://github.com/TUTODECODE-FR/tdc-sdk/releases">Releases</a> ·
<a href="TDC_SPEC.md">Spécification .tdc</a> ·
<a href="#contribuer">Contribuer</a>
</p>

</div>

## Ce que contient ce dépôt

| Dossier | Contenu |
| :--- | :--- |
| `TDC-Studio-IDE-App/` | TDC Studio, l'éditeur visuel (Flutter) pour Windows, macOS et Linux |
| `vscode-tdc/` | Extension Visual Studio Code / VSCodium : coloration, extraits, vérification |
| `tdc` | Outil en ligne de commande : vérifier, inspecter et convertir des cours |
| `TDC_SPEC.md` | Spécification du format `.tdc` (version 2) |

Un enseignant peut ainsi écrire ses propres cours, adaptés à sa progression ou à son référentiel, et les distribuer à ses élèves qui les ouvrent dans T2DECODE, sans connexion.

## TDC Studio

Téléchargez la dernière version : [Windows](https://github.com/TUTODECODE-FR/tdc-sdk/releases/latest/download/TDC-Studio-Windows.zip), [macOS](https://github.com/TUTODECODE-FR/tdc-sdk/releases/latest/download/TDC-Studio-macOS.dmg), [Linux](https://github.com/TUTODECODE-FR/tdc-sdk/releases/latest/download/TDC-Studio-Linux.tar.gz). Toutes les versions et leurs empreintes SHA-256 : [Releases](https://github.com/TUTODECODE-FR/tdc-sdk/releases).

L'éditeur propose un formulaire guidé, un éditeur avec diagnostic de syntaxe en direct, la signature des cours (Ed25519), un choix d'icônes et un aperçu identique à ce que verra l'élève dans T2DECODE.

## Extension VS Code

Pour écrire les cours dans Visual Studio Code ou VSCodium.

1. Téléchargez [`vscode-tdc-language-1.1.0.vsix`](vscode-tdc/vscode-tdc-language-1.1.0.vsix).
2. Dans VS Code : panneau *Extensions*, menu `⋯`, *Installer depuis un fichier VSIX…*

Ou en ligne de commande :

```bash
code --install-extension vscode-tdc/vscode-tdc-language-1.1.0.vsix
codium --install-extension vscode-tdc/vscode-tdc-language-1.1.0.vsix
```

Extraits disponibles dans un fichier `.tdc` (taper le préfixe puis `Tab`) :

| Préfixe | Génère |
| :--- | :--- |
| `tdc-course` | un squelette de cours complet (métadonnées, module, questionnaire) |
| `tdc-module` | un chapitre avec sa durée et son contenu Markdown |
| `tdc-quiz` | un bloc de questionnaire |
| `tdc-question` | une question avec options, bonne réponse et explication |
| `tdc-codeblock` | un bloc de code ou un exercice pratique |
| `tdc-category-custom` | une catégorie personnalisée |

## Outil en ligne de commande

```bash
./tdc check mon_cours.tdc                            # vérifier la syntaxe (lignes en erreur)
./tdc info mon_cours.tdc                             # métadonnées et état de la signature
./tdc convert-json ancien_cours.json -o mon_cours.tdc   # convertir un ancien cours JSON
```

## Exemple de cours

```tdc
course "ansible-automation" {
  title: "Ansible : automatiser une infrastructure"
  description: "Configurer un parc de serveurs avec quelques playbooks YAML."
  category: devops
  level: intermediate
  duration: 3h
  keywords: ["ansible", "devops", "automation", "yaml", "ssh"]

  module "mod-1" {
    title: "1. Playbooks et inventaires"
    duration: 30min
    content """
# Introduction à Ansible
Ansible automatise sans agent, en passant par OpenSSH.
    """

    quiz {
      question "Quel protocole Ansible utilise-t-il par défaut pour joindre les machines ?" {
        options: ["SSH", "Telnet", "RDP", "SNMP"]
        correctAnswer: 0
        explanation: "Ansible n'installe pas d'agent : il passe par OpenSSH."
      }
    }
  }
}
```

La syntaxe complète est décrite dans [TDC_SPEC.md](TDC_SPEC.md).

## Compiler TDC Studio

Prérequis : Flutter et les outils de compilation natifs du système (Visual Studio 2022 avec C++ sous Windows, Xcode sous macOS, `clang cmake ninja-build pkg-config libgtk-3-dev` sous Debian/Ubuntu).

```bash
git clone https://github.com/TUTODECODE-FR/tdc-sdk.git
cd tdc-sdk/TDC-Studio-IDE-App
flutter pub get
flutter build macos      # ou : flutter build windows / flutter build linux
```

## Contribuer

- Bug ou idée : [tickets GitHub](https://github.com/TUTODECODE-FR/tdc-sdk/issues)
- Contribuer au code, à la documentation ou aux cours : [CONTRIBUTING.md](CONTRIBUTING.md) (commits signés `Signed-off-by`) et [VOLUNTEER_BOARD.md](VOLUNTEER_BOARD.md)
- Contributeurs : [CONTRIBUTORS.md](CONTRIBUTORS.md)

## Soutenir l'association

TUTODECODE est une association à but non lucratif. Les dons servent à financer l'hébergement, la signature des logiciels et le temps de développement : [liberapay.com/tutodecode](https://liberapay.com/tutodecode/donate).

## Licence et éditeur

Logiciel libre sous licence [GNU GPL v3](LICENSE).

Dépôt principal : GitHub. Miroir : [GitLab](https://gitlab.com/tutodecode-org/tdc-sdk).

---

<div align="center">
<sub>
© 2026 Association TUTODECODE · loi 1901 · SIREN 102 763 133 · RNA W134011896 · Saint-Victoret (13)<br>
Fondée et présidée par Maxime MARTIN CIVET · <a href="https://tutodecode.org">tutodecode.org</a> · <a href="https://github.com/TUTODECODE-FR">GitHub</a><br>
<strong>Apprendre. Construire. Comprendre.</strong>
</sub>
</div>
