# Bibliothèques nécessaires
import json          # Convertir les données Python en format JSON
import time          # Gérer le temps et les pauses entre les envois
import random        # Générer des valeurs aléatoires si une donnée manque
import pandas as pd  # Lire et manipuler le fichier CSV
from kafka import KafkaProducer  # Envoyer les données vers Kafka

# Charger le fichier CSV contenant les données nettoyées du trafic
df = pd.read_csv("/workspaces/hadoop-workshop/Projet Traffic/data/traffic_clean.csv")

# Nettoyer les noms des colonnes pour enlever les espaces inutiles
df.columns = df.columns.str.strip()

# Définir les zones utilisées dans le projet
valid_zones = ["Massira", "Medina", "Gueliz"]

# Nettoyer la colonne Zone :
# - convertir en texte
# - enlever les espaces
# - mettre la première lettre en majuscule
df["Zone"] = df["Zone"].astype(str).str.strip().str.capitalize()

# Garder uniquement les lignes correspondant aux trois zones étudiées
df = df[df["Zone"].isin(valid_zones)].copy()

# Vérifier si les données des zones existent
# Si aucune ligne n'est trouvée, arrêter le programme avec une erreur
if df.empty:
    raise ValueError("Aucune donnée trouvée pour Massira, Medina et Gueliz.")

# Créer le producteur Kafka
# bootstrap_servers indique l'adresse du serveur Kafka
# value_serializer transforme le message Python en JSON encodé en UTF-8
producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda v: json.dumps(v).encode("utf-8")
)

# Nom du topic Kafka où les messages seront envoyés
topic_name = "traffic_topic"

print("Producer lancé... envoi des données temps réel")

# Boucle infinie pour simuler un flux de données en temps réel
while True:

    # À chaque cycle, envoyer un événement pour chaque zone
    for zone in valid_zones:

        # Filtrer les données de la zone actuelle
        zone_data = df[df["Zone"] == zone]

        # Si aucune donnée n'existe pour cette zone, passer à la suivante
        if zone_data.empty:
            continue

        # Choisir une ligne aléatoire dans les données de la zone
        row = zone_data.sample(1).iloc[0]

        # Récupérer le nombre de voitures
        # Si la colonne n'existe pas, générer une valeur aléatoire
        car = int(row["CarCount"]) if "CarCount" in row else random.randint(10, 80)

        # Récupérer le nombre de motos
        bike = int(row["BikeCount"]) if "BikeCount" in row else random.randint(5, 40)

        # Récupérer le nombre de bus
        bus = int(row["BusCount"]) if "BusCount" in row else random.randint(0, 10)

        # Récupérer le nombre de camions
        truck = int(row["TruckCount"]) if "TruckCount" in row else random.randint(0, 8)

        # Calculer le nombre total de véhicules
        vehicle_count = car + bike + bus + truck

        # Simuler la vitesse moyenne selon le volume du trafic
        # Plus il y a de véhicules, plus la vitesse est faible
        if vehicle_count < 60:
            avg_speed = random.randint(35, 55)   # trafic fluide
        elif vehicle_count < 110:
            avg_speed = random.randint(20, 34)   # trafic moyen
        elif vehicle_count < 160:
            avg_speed = random.randint(10, 19)   # trafic dense
        else:
            avg_speed = random.randint(3, 9)     # trafic bloqué

        # Construire le message envoyé à Kafka
        message = {
            "route": zone,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "car_count": car,
            "bike_count": bike,
            "bus_count": bus,
            "truck_count": truck,
            "vehicle_count": vehicle_count,
            "avg_speed": avg_speed
        }

        # Envoyer le message vers Kafka dans le topic traffic_topic
        producer.send(topic_name, value=message)

        # Afficher le message envoyé dans le terminal pour vérifier
        print("Envoyé :", message)

    # Forcer l'envoi de tous les messages en attente vers Kafka
    producer.flush()

    # Attendre 2 secondes avant le prochain cycle
    # Cela simule un envoi temps réel régulier
    time.sleep(2)