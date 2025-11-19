# Gmail Tracker 📧

Application Python qui surveille votre boîte Gmail et télécharge automatiquement les pièces jointes dans des dossiers organisés.

## 🎯 Fonctionnalités

- ✅ Surveillance automatique de votre boîte Gmail
- 📁 Création automatique de dossiers pour chaque email
- 📎 Téléchargement automatique des pièces jointes
- 📝 Sauvegarde des informations de l'email (expéditeur, sujet, date)
- ⏰ Mode surveillance continue ou vérification unique

## 📋 Prérequis

- Python 3.7 ou supérieur
- Un compte Gmail
- Accès à Google Cloud Console

## 🚀 Installation

### 1. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 2. Configurer l'API Gmail

Pour utiliser cette application, vous devez créer un projet dans Google Cloud Console et activer l'API Gmail :

#### Étape 1 : Créer un projet Google Cloud

1. Allez sur [Google Cloud Console](https://console.cloud.google.com/)
2. Créez un nouveau projet ou sélectionnez un projet existant
3. Notez l'ID de votre projet

#### Étape 2 : Activer l'API Gmail

1. Dans le menu de navigation, allez dans "APIs & Services" > "Library"
2. Recherchez "Gmail API"
3. Cliquez sur "Enable" (Activer)

#### Étape 3 : Créer les credentials OAuth 2.0

1. Allez dans "APIs & Services" > "Credentials"
2. Cliquez sur "Create Credentials" > "OAuth client ID"
3. Si demandé, configurez l'écran de consentement OAuth :
   - Choisissez "External" (Externe)
   - Remplissez les informations requises (nom de l'application, email)
   - Ajoutez votre email dans les "Test users"
   - Sauvegardez
4. Créez les credentials :
   - Type d'application : **Desktop app** (Application de bureau)
   - Donnez-lui un nom (ex: "Gmail Tracker")
5. Téléchargez le fichier JSON
6. Renommez le fichier en `credentials.json`
7. Placez `credentials.json` dans le dossier du projet

#### Étape 4 : Structure des fichiers

Votre dossier doit ressembler à ça :

```
gmaiLTracker/
├── credentials.json       (à créer - vos credentials Google)
├── gmail_tracker.py       (script principal)
├── requirements.txt       (dépendances)
└── README.md             (ce fichier)
```

## 🎮 Utilisation

### Lancer l'application

```bash
python gmail_tracker.py
```

### Première utilisation

La première fois que vous lancez l'application :

1. Une fenêtre de navigateur s'ouvrira
2. Connectez-vous avec votre compte Gmail
3. Autorisez l'application à lire vos emails
4. Un fichier `token.json` sera créé automatiquement (ne le partagez jamais !)

### Modes disponibles

#### Mode 1 : Vérification unique
Vérifie une seule fois les nouveaux emails, télécharge les pièces jointes, puis s'arrête.

#### Mode 2 : Surveillance continue
Vérifie continuellement les nouveaux emails à intervalle régulier (par défaut : 60 secondes).

## 📁 Organisation des fichiers

Les emails sont sauvegardés dans le dossier `emails_downloads/` avec la structure suivante :

```
emails_downloads/
├── 20240115_143022_John Doe_Facture/
│   ├── info.txt                    (informations de l'email)
│   ├── facture.pdf                 (pièce jointe 1)
│   └── document.docx               (pièce jointe 2)
├── 20240115_144530_Marie Martin_Photos/
│   ├── info.txt
│   └── photo.jpg
```

Chaque dossier contient :
- **info.txt** : Expéditeur, sujet, date de l'email
- Les **pièces jointes** de l'email

## 🔒 Sécurité

- ⚠️ Ne partagez **JAMAIS** vos fichiers `credentials.json` ou `token.json`
- Ces fichiers contiennent des informations sensibles
- Ajoutez-les à votre `.gitignore` si vous utilisez Git

## ⚙️ Configuration

Vous pouvez personnaliser :

- **Dossier de destination** : Modifier `output_dir` dans le code
- **Intervalle de vérification** : Spécifier en secondes lors du lancement
- **Filtres d'emails** : Modifier la query dans la méthode `get_new_messages()`

## 🐛 Dépannage

### Erreur "credentials.json not found"
➡️ Vous devez créer et télécharger le fichier credentials depuis Google Cloud Console

### Erreur "API not enabled"
➡️ Activez l'API Gmail dans Google Cloud Console

### Erreur d'authentification
➡️ Supprimez `token.json` et relancez l'application pour vous reconnecter

## 📝 Notes

- L'application ne supprime ni ne modifie vos emails
- Elle accède uniquement en lecture seule
- Les emails restent dans votre boîte Gmail

## 🤝 Contribution

N'hésitez pas à améliorer ce projet !

## 📄 Licence

Projet d'apprentissage - Utilisez librement !

---

**Bon tracking ! 📬**
