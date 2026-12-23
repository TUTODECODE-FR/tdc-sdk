# Extension VS Code : TUTODECODE Script (`.tdc`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue.svg)]()
[![DSL Version](https://img.shields.io/badge/TDC--DSL-v2.0-emerald.svg)](https://gitlab.com/tutodecode-org/tdc-sdk)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)

Extension pour éditer les cours au format **`.tdc` (TUTODECODE Course DSL v2)**.

Elle fournit la coloration syntaxique, des diagnostics, une aide au survol, des snippets et une commande pour ouvrir le fichier dans TDC Studio.

---

## Démarrage rapide

### 1. Créez un fichier `.tdc`
- Dans VS Code, faites **Fichier > Nouveau fichier** (`Ctrl + N` ou `Cmd + N`).
- Enregistrez-le sous le nom **`mon_premier_cours.tdc`**.

### 2. Insérez un squelette de cours
- Dans le fichier vide, tapez :
  ```
  course
  ```
- Appuyez sur **`Tab`** ou **`Entrée`** : le squelette d'un cours avec métadonnées, module et QCM est inséré.

### 3. Rédigez les modules et les QCM
- Passez d'un champ à l'autre avec `Tab` pour renseigner le titre, la catégorie, le contenu Markdown et les questions.

---

## Snippets disponibles

Tapez le préfixe puis appuyez sur `Tab` :

| Préfixe | Description |
| :--- | :--- |
| **`course`** | Structure d'un cours `.tdc` avec métadonnées, un premier module et une question. |
| **`module`** | Nouveau module avec durée et bloc Markdown `""" ... """`. |
| **`question`** | Question de QCM avec bonne réponse (`+`), mauvaise réponse (`-`) et explication. |

---

## Exemple de fichier `.tdc`

```tdc
category custom "devops" {
  label: "DevOps & CI/CD"
  color: mint
  icon: Rocket
}

course "ansible-automation" {
  title: "Ansible : automatisation d'infrastructure"
  description: "Déploiement et configuration de serveurs avec des playbooks YAML."
  category: devops
  accent: mint
  level: intermediate
  duration: 3h
  icon: Rocket
  author: "Marc DevOps"
  author-key: "FP-a89b2c41"
  keywords: ["ansible", "devops", "automation", "yaml", "ssh"]

  module "mod-1" {
    title: "1. Playbooks et Inventaires"
    duration: 30min
    content """
# Introduction à Ansible
Ansible permet l'automatisation sans agent (*agentless*) via OpenSSH.
    """

    quiz {
      question "Quel protocole utilise Ansible par défaut pour se connecter aux nœuds ?" {
        + "SSH"
        - "Telnet"
        - "RDP"
        - "SNMP"
        explanation: "Ansible est agentless et s'appuie sur OpenSSH."
      }
    }
  }
}
```

---

## Validation en terminal (CLI `tdc`)

La CLI `tdc` se trouve à la racine du dépôt tdc-sdk. Depuis le terminal intégré de VS Code :

```bash
# Vérifier la syntaxe
./tdc check mon_premier_cours.tdc
```

---

## Liens

- **Documentation & Spécification complète** : [TDC_SPEC.md](https://gitlab.com/tutodecode-org/tdc-sdk/-/blob/main/TDC_SPEC.md)
- **Dépôt GitLab TDC-SDK** : [https://gitlab.com/tutodecode-org/tdc-sdk](https://gitlab.com/tutodecode-org/tdc-sdk)
- **Soutenir le projet** : [https://liberapay.com/tutodecode/donate](https://liberapay.com/tutodecode/donate)
- **Site** : [https://tutodecode.org](https://tutodecode.org)

---

<div align="center">

**TDC-SDK** — Édité par l'Association TUTODECODE (Loi 1901, SIREN 102 763 133)

© 2026 Association TUTODECODE. Tous droits réservés.

</div>
