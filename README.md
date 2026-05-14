# 🚦 Smart Traffic Marrakech

## 📌 Description
Smart Traffic Marrakech est un projet Big Data permettant de surveiller et analyser le trafic urbain en temps réel dans les zones Medina, Gueliz et Massira.

Le projet utilise une architecture de streaming basée sur Kafka, Spark Streaming, PostgreSQL et Streamlit.

---

## 🎯 Objectifs
- Simuler des données de trafic en temps réel
- Envoyer les données vers Kafka
- Traiter les données avec Spark Streaming
- Stocker les résultats dans PostgreSQL
- Visualiser le trafic dans un dashboard interactif

---

## 🏗️ Architecture

```text
CSV Dataset
    ↓
Producer Python
    ↓
Apache Kafka
    ↓
Apache Spark Streaming
    ↓
PostgreSQL
    ↓
Dashboard Streamlit
````

---

## 🛠️ Technologies utilisées

* Python
* Pandas
* Apache Kafka
* Apache Spark Streaming
* PostgreSQL
* Streamlit
* Folium / OpenStreetMap
* VS Code Dev Container

---

## 📁 Structure du projet

```text
Projet Traffic/
│
├── dashboard/
│   └── app.py
│
├── data/
│   ├── TrafficTwoMonth.csv
│   ├── traffic_clean.csv
│   └── result.csv
│
├── database/
│   ├── db_config.py
│   └── init_db.sql
│
├── kafka/
│   └── producer.py
│
├── notebooks/
│   └── analysis.ipynb
│
└── spark/
    └── consumer.py
```

---

## 📊 Dataset

Le dataset utilisé est `TrafficTwoMonth.csv`.

Il contient environ **5953 lignes** avec les colonnes principales :

* Date
* Time
* CarCount
* BikeCount
* BusCount
* TruckCount
* Total
* Traffic Situation

---

## 🗄️ Base de données

Deux tables PostgreSQL sont utilisées :

### traffic_realtime

Stocke la dernière situation de chaque zone.

### traffic_history

Stocke l’historique complet du trafic.

---

## ▶️ Lancement du projet

### 1. Démarrer PostgreSQL

```bash
sudo service postgresql start
```

### 2. Démarrer Zookeeper

```bash
cd /opt/kafka
zookeeper-server-start.sh config/zookeeper.properties
```

### 3. Démarrer Kafka

```bash
cd /opt/kafka
kafka-server-start.sh config/server.properties
```

### 4. Vérifier le topic Kafka

```bash
kafka-topics.sh --list --bootstrap-server localhost:9092
```

Si le topic n’existe pas :

```bash
kafka-topics.sh --create \
--topic traffic_topic \
--bootstrap-server localhost:9092 \
--partitions 1 \
--replication-factor 1
```

### 5. Lancer le Producer

```bash
cd "/workspaces/hadoop-workshop/Projet Traffic/kafka"
python3 producer.py
```

### 6. Lancer Spark Consumer

```bash
cd "/workspaces/hadoop-workshop/Projet Traffic/spark"

PYTHONPATH=/home/hadoop/.local/lib/python3.10/site-packages \
PYSPARK_PYTHON=python3 \
spark-submit \
--packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0 \
consumer.py
```

### 7. Lancer le Dashboard

```bash
cd "/workspaces/hadoop-workshop/Projet Traffic/dashboard"
python3 -m streamlit run app.py --server.port 8502
```

Puis ouvrir :

```text
http://localhost:8502
```

---

## 📈 Fonctionnalités du dashboard

* Indicateurs temps réel
* Carte interactive
* État du trafic par couleur
* Tableau des données actuelles
* Graphiques d’évolution
* Historique récent

---

## 🎨 États du trafic

* Vert : trafic fluide
* Orange : trafic moyen
* Rouge : trafic dense
* Rouge foncé : trafic bloqué

---



---
## ✅ Conclusion

Ce projet montre comment utiliser les technologies Big Data pour construire un système de surveillance du trafic urbain en temps réel.

Il combine ingestion, streaming, traitement, stockage et visualisation des données.

---

## 🚀 Améliorations possibles

* Intégrer des données GPS réelles
* Ajouter une prédiction avec Machine Learning
* Développer une application mobile
* Ajouter des alertes automatiques
* Étendre le système à plusieurs villes

```
```
