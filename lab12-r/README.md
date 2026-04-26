# 🏠 Lab 12 - Portail Immobilier

**Gestion Immobilière Professionnelle - Données Semi-Structurées**

Un système complet de gestion immobilière utilisant **XML** pour le stockage et **XSD** pour la validation. Projet académique pour l'année 2025-2026.

---

## 📋 Vue d'ensemble du projet

Ce projet démontre:
- ✅ **Stockage XML**: Toutes les données immobilières en format XML
- ✅ **Validation XSD**: Schéma XSD robuste avec contraintes précises
- ✅ **Interface Web Dynamique**: Application Flask responsive et moderne
- ✅ **Opérations CRUD**: Gestion complète des biens immobiliers
- ✅ **Filtrage & Recherche**: Recherche avancée et filtres personnalisés
- ✅ **API REST**: Endpoints JSON pour accès programmatique
- ✅ **Intégrité des données**: Validation stricte sur tous les niveaux

---

## 🚀 Démarrage Rapide

### Prérequis
- Python 3.7+
- pip (gestionnaire de paquets Python)

### Installation

#### 1. Accédez au répertoire du projet
```bash
cd dss\lab12-realestate
```

#### 2. Installez les dépendances
```bash
pip install -r requirements.txt
```

#### 3. Lancez l'application
```bash
python app.py
```

#### 4. Ou utilisez les scripts de démarrage
```bash
# Windows
START.bat

# Linux/macOS
./START.sh
```

L'application démarre à: **http://localhost:5002**

---

## � Accès Administrateur

### Identifiants par défaut
- **Utilisateur** : `admin`
- **Mot de passe** : `admin123`

### Fonctionnalités admin
- ✅ Gestion complète des biens immobiliers
- ✅ Accès aux statistiques détaillées
- ✅ Validation et modification des données
- ✅ Export XML et API REST

---

## �📁 Structure du projet

```
lab12-realestate/
├── app.py                    # Application Flask & routes
├── property_manager.py       # Gestion XML & validation XSD
├── schema.xsd                # Schéma XSD pour validation
├── requirements.txt          # Dépendances Python
│
├── data/
│   └── properties.xml        # Fichier de données XML
│
├── templates/                # Pages HTML
│   ├── base.html            # Template de base
│   ├── index.html           # Liste des biens
│   ├── add_property.html    # Formulaire ajout
│   ├── view_property.html   # Détails du bien
│   ├── edit_property.html   # Formulaire modification
│   ├── search.html          # Résultats recherche
│   ├── filter.html          # Biens filtrés
│   ├── stats.html           # Statistiques
│   ├── 404.html             # Page erreur
│   └── 500.html             # Erreur serveur
│
├── static/
│   ├── css/style.css         # Feuille de styles
│   └── js/main.js            # Scripts JavaScript
│
└── Documentation
    ├── README.md             # Ce fichier
    ├── PROJECT.md            # Checklist complète
    ├── START.bat             # Lancement Windows
    └── START.sh              # Lancement Linux/Mac
```

---

## ✨ Fonctionnalités

### 1. **Consultation des Biens**
- Affichage en grille des propriétés disponibles
- Information complète: prix, localisation, caractéristiques
- Badges de statut (à vendre, à louer, vendu, loué)

### 2. **Authentification**
- **Vue Visiteur**: Accès libre à la consultation des biens (sans connexion)
- **Vue Utilisateur**: Inscription et connexion pour accéder aux favoris
  - Création de compte utilisateur avec nom, email et mot de passe
  - Connexion avec nom d'utilisateur et mot de passe
  - Favoris persistants sauvegardés par utilisateur
- **Vue Administrateur**: Connexion requise pour la gestion (accès via URL directe `/admin/login`)
  - Identifiant: `admin` / Mot de passe: `admin123`
  - Accès complet à l'ajout, modification et suppression des biens
- Gestion des sessions avec protection CSRF

### 3. **Favoris (Utilisateurs inscrits)**
- Ajouter/retirer des biens des favoris
- Liste personnelle des biens favoris
- Favoris sauvegardés de manière persistante par utilisateur

### 4. **Statistiques (Administrateurs uniquement)**
- Accès protégé aux statistiques des biens
- Métriques : nombre total, prix moyen, surface moyenne
- Distribution par type et statut de propriété

### 5. **Ajouter un Bien**
- Formulaire complet avec validation
- Champs: titre, description, type, prix, localisation, détails techniques
- Validation XSD automatique
- Équipements multiples (parking, jardin, piscine, etc.)

### 6. **Consulter Détails**
- Vue complète du bien avec toutes les informations
- Prévisualisation des données XML
- Informations de contact du vendeur/agent
- Options de modification ou suppression

### 7. **Modifier un Bien**
- Mise à jour complète des propriétés
- Re-validation XSD après modification

### 8. **Supprimer un Bien**
- Suppression sécurisée avec confirmation
- Suppression définitive de la base de données

### 9. **Recherche Avancée**
- Recherche par titre du bien
- Recherche par localité (ville, province)
- Résultats instantanés

### 10. **Filtrage**
- Filtrer par statut (à vendre, à louer, vendu)
- Filtrer par type de bien
- Filtrer par gamme de prix

### 11. **API REST**
- `/api/properties` - Exporter tous les biens en XML
- `/api/property/<id>` - Obtenir un bien (JSON)
- `/api/schema` - Télécharger le schéma XSD
- `/api/stats` - Statistiques en JSON
- Filtrer par statut (à vendre, à louer, vendu)
- Filtrer par type de bien
- Filtrer par gamme de prix

### 10. **Statistiques**
- Total de biens
- Prix moyen
- Surface moyenne
- Distribution par type
- Distribution par statut

### 11. **API REST**
- `/api/properties` - Exporter tous les biens en XML
- `/api/property/<id>` - Obtenir un bien (JSON)
- `/api/schema` - Télécharger le schéma XSD
- `/api/stats` - Statistiques en JSON

---

## 🔍 Schéma XSD

Le schéma XSD définit une validation stricte pour tous les biens:

### Structure d'une Propriété

```xml
<property>
    <id>string (unique)</id>
    <title>string (obligatoire)</title>
    <description>string</description>
    <type>enum (Maison|Appart|Villa|...)</type>
    <status>enum (à vendre|à louer|...)</status>
    <price>
        <amount>decimal (0-999999999.99)</amount>
        <currency>string (ex: DZD)</currency>
    </price>
    <location>
        <street>string (obligatoire)</street>
        <city>string (obligatoire)</city>
        <zipCode>string</zipCode>
        <province>string</province>
        <country>string (défaut: Algérie)</country>
        <latitude>decimal (-180 à 180)</latitude>
        <longitude>decimal (-180 à 180)</longitude>
    </location>
    <details>
        <surface>decimal (> 0.1 m²)</surface>
        <landArea>decimal</landArea>
        <rooms>positiveInteger</rooms>
        <bathrooms>positiveInteger</bathrooms>
        <kitchens>positiveInteger</kitchens>
        <floors>positiveInteger</floors>
        <yearBuilt>gYear</yearBuilt>
        <condition>enum (Neuf|Bon|Moyen|...)</condition>
    </details>
    <features>
        <item>string (0-10 équipements)</item>
    </features>
    <contact>
        <name>string (obligatoire)</name>
        <email>string (obligatoire)</email>
        <phone>string (obligatoire)</phone>
        <agentType>enum (Propriétaire|Agence|...)</agentType>
    </contact>
    <dateAdded>date (YYYY-MM-DD)</dateAdded>
</property>
```

### Types Énumérés

**Type de Bien:**
- Maison, Appartement, Villa, Terrain, Bureau, Commerce, Immeuble, Studio

**Statut:**
- à vendre, vendu, à louer, loué, en construction

**Condition:**
- Neuf, Très bon, Bon, Moyen, Rénové, À rénover

**Type d'Agent:**
- Propriétaire, Agence, Agent immobilier

---

## 🛠️ Gestion des Données XML

### Classe PropertyManager

Responsable de toutes les opérations XML:

```python
pm = PropertyManager()

# CRUD
pm.add_property(data)              # Ajouter
pm.get_property(id)                # Récupérer
pm.get_all_properties()            # Tous les biens
pm.update_property(id, data)       # Modifier
pm.delete_property(id)             # Supprimer

# Recherche & Filtrage
pm.search_properties(query)         # Recherche
pm.filter_by_type(type)             # Par type
pm.filter_by_status(status)         # Par statut
pm.filter_by_price_range(min, max)  # Par prix

# Statistiques
pm.get_statistics()                 # Stats complètes
```

### Validation XSD

- **Validation stricte**: Tous les ajouts/modifications
- **Contraintes appliquées**:
  - Champs obligatoires
  - Types de données précis
  - Énumérations strictes
  - Plages de valeurs (prix min/max)
  - Formats de coordonnées GPS
  - Unicité des IDs
- **Messages d'erreur détaillés**

---

## 📊 Données d'Exemple

Le projet inclut 5 propriétés pré-chargées:

1. **Maison Familiale** (Alger) - À vendre - 25M DZD
2. **Appartement Centre-Ville** (Annaba) - À louer - 50K DZD/mois
3. **Villa Luxe** (Tipaza) - À vendre - 85M DZD
4. **Terrain Constructible** (Blida) - À vendre - 8M DZD
5. **Bureau Commercial** (Alger) - À louer - 150K DZD/mois

---

## 🎨 Interface Utilisateur

### Design
- **Thème moderne**: Dégradés terracotta et couleurs chaudes
- **Responsive**: Mobile-first, adapté tous les écrans
- **Accessibilité**: Navigation claire, formulaires intuitifs
- **Animations**: Transitions fluides et visuellement agréables

### Pages Principales
- **Accueil**: Grille des biens avec filtrage
- **Ajouter**: Formulaire en sections avec validation
- **Détails**: Vue complète avec prévisualisation XML
- **Modifier**: Formulaire pré-rempli
- **Statistiques**: Graphiques et analyses
- **Recherche/Filtrage**: Résultats dynamiques

---

## 📡 API REST

### Exemples de Requêtes

**Obtenir tous les biens (XML):**
```bash
curl http://localhost:5002/api/properties
```

**Obtenir un bien spécifique (JSON):**
```bash
curl http://localhost:5002/api/property/prop001
```

**Obtenir le schéma XSD:**
```bash
curl http://localhost:5002/api/schema
```

**Obtenir les statistiques:**
```bash
curl http://localhost:5002/api/stats
```

---

## ✔️ Points Forts du Projet

### Pour l'Académique

1. **Validation XSD Sophistiquée**
   - Schéma complet et complexe
   - Contraintes multiples et précises
   - Types dérivés et énumérations
   - Messages d'erreur détaillés

2. **Gestion XML Robuste**
   - Parsing et génération XML avec lxml
   - Gestion des namespaces
   - Validation stricte à chaque opération
   - Unicité et intégrité des données

3. **Architecture Professionnelle**
   - Séparation concerns (models/views/controllers)
   - Gestion d'erreurs complète
   - Code bien documenté
   - Structure modulaire

4. **Interface Impressionnante**
   - Design moderne et responsive
   - UX intuitive et intuitive
   - Feedback utilisateur clair
   - Performance optimale

---

## 🔧 Configuration

### Port (par défaut: 5002)
```python
# Dans app.py, dernière ligne:
app.run(debug=True, port=5002)
```

### Mode Debug
```python
# Pour désactiver en production:
app.run(debug=False, port=5002)
```

---

## 📝 Notes Techniques

- **Stockage données**: Fichier XML local
- **Validation**: XSD lors de chaque sauvegarde
- **IDs**: Générés automatiquement (UUID truncated)
- **Dates**: Format ISO 8601 (YYYY-MM-DD)
- **Devise**: Dinars Algériens (DZD) par défaut
- **Encodage**: UTF-8 pour tous les fichiers

---

## 🎓 Concepts Académiques Couverts

1. **Données Semi-Structurées**
   - XML vs. JSON
   - Avantages du schéma XSD

2. **Validation de Données**
   - Validation côté serveur
   - Validation côté client

3. **Architecture Web**
   - MVC Pattern
   - RESTful Design

4. **Gestion de Fichiers**
   - Lecture/écriture XML
   - Gestion d'erreurs

5. **Interface Utilisateur**
   - Responsive Design
   - User Experience

---

## 🚀 Extension Possible

- Authentification utilisateurs
- Base de données (SQLite/PostgreSQL)
- Galerie d'images
- Cartes intégrées (Google Maps)
- Export PDF
- Notifications email
- Système de notation
- Comparaison de biens

---

## 📞 Support

Pour des questions sur ce projet, consultez:
- `schema.xsd` - Définition du schéma
- `property_manager.py` - Gestion des données
- `app.py` - Routes et logique métier
- Code source commenté

---

**Status Projet**: ✅ **TERMINÉ**

**Soumission**: 30 Mars 2026  
**Session Académique**: 2025-2026  
**Cours**: Lab 12 - Données Semi-Structurées  
**Niveau**: L3 Informatique  
**Université**: University of Science and Technology
