import os
import sys
import psycopg2
from psycopg2.extras import execute_values
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json, when
from pyspark.sql.types import StructType, StringType, IntegerType

# Ajouter le dossier racine du projet au path Python
# pour pouvoir importer database/db_config.py
project_root = "/workspaces/hadoop-workshop/Projet Traffic"
if project_root not in sys.path:
    sys.path.append(project_root)

from database.db_config import DB_CONFIG

# Création de la session Spark
spark = (
    SparkSession.builder
    .appName("Traffic Kafka Consumer")
    .config("spark.sql.shuffle.partitions", "1")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

# Schéma des messages reçus depuis Kafka
schema = (
    StructType()
    .add("route", StringType(), True)
    .add("timestamp", StringType(), True)
    .add("car_count", IntegerType(), True)
    .add("bike_count", IntegerType(), True)
    .add("bus_count", IntegerType(), True)
    .add("truck_count", IntegerType(), True)
    .add("vehicle_count", IntegerType(), True)
    .add("avg_speed", IntegerType(), True)
)

# Lecture du flux Kafka
kafka_df = (
    spark.readStream
    .format("kafka")
    .option("kafka.bootstrap.servers", "localhost:9092")
    .option("subscribe", "traffic_topic")
    .option("startingOffsets", "latest")
    .load()
)

# Transformation JSON en colonnes structurées
parsed_df = (
    kafka_df.selectExpr("CAST(value AS STRING) as json_value")
    .select(from_json(col("json_value"), schema).alias("data"))
    .select("data.*")
)

# Ajout de la logique métier
result_df = (
    parsed_df
    .withColumn(
        "traffic_state",
        when((col("avg_speed") >= 35) & (col("vehicle_count") < 60), "Fluide")
        .when((col("avg_speed") >= 20) & (col("vehicle_count") < 110), "Moyen")
        .when(col("avg_speed") >= 10, "Dense")
        .otherwise("Bloqué")
    )
    .withColumn(
        "congestion",
        when(col("traffic_state").isin("Dense", "Bloqué"), True).otherwise(False)
    )
)
# Cette fonction est appelée automatiquement par Spark à chaque micro-batch
# Un micro-batch = petit groupe de messages reçus depuis Kafka
def write_to_postgres(batch_df, batch_id):
    conn = None
    cur = None

    try:
        # Vérifier si le batch est vide
        if batch_df.isEmpty():
            return

        # Convertir le batch Spark en DataFrame Pandas
        # Cela facilite l’insertion dans PostgreSQL
        pdf = batch_df.toPandas()

        if pdf.empty:
            return

        # Trier par timestamp pour garder la dernière valeur de chaque route
        # Utile pour garder la dernière valeur de chaque route
        pdf = pdf.sort_values("timestamp")

                # Connexion à PostgreSQL avec les paramètres du fichier db_config.py
        conn = psycopg2.connect(
            host=DB_CONFIG["host"],
            port=DB_CONFIG["port"],
            database=DB_CONFIG["database"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"]
        )
        cur = conn.cursor()

        # 1) Insertion dans la table historique
        history_rows = [
            (
                row["route"],
                row["timestamp"],
                row["car_count"],
                row["bike_count"],
                row["bus_count"],
                row["truck_count"],
                row["vehicle_count"],
                row["avg_speed"],
                row["traffic_state"],
                row["congestion"]
            )
            for _, row in pdf.iterrows()
        ]
            # Insertion rapide de toutes les lignes du batch
        execute_values(
            cur,
            """
            INSERT INTO traffic_history
            (route, timestamp, car_count, bike_count, bus_count, truck_count,
             vehicle_count, avg_speed, traffic_state, congestion)
            VALUES %s
            """,
            history_rows
        )

        # 2) Mise à jour de la table temps réel
        latest_pdf = pdf.groupby("route", as_index=False).tail(1)

        for _, row in latest_pdf.iterrows():
          # ON CONFLICT(route) signifie :
            # si la route existe déjà, on met à jour la ligne
            # sinon, on insère une nouvelle ligne
            cur.execute(
                """
                INSERT INTO traffic_realtime
                (route, timestamp, car_count, bike_count, bus_count, truck_count,
                 vehicle_count, avg_speed, traffic_state, congestion)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (route)
                DO UPDATE SET
                    timestamp = EXCLUDED.timestamp,
                    car_count = EXCLUDED.car_count,
                    bike_count = EXCLUDED.bike_count,
                    bus_count = EXCLUDED.bus_count,
                    truck_count = EXCLUDED.truck_count,
                    vehicle_count = EXCLUDED.vehicle_count,
                    avg_speed = EXCLUDED.avg_speed,
                    traffic_state = EXCLUDED.traffic_state,
                    congestion = EXCLUDED.congestion
                """,
                (
                    row["route"],
                    row["timestamp"],
                    row["car_count"],
                    row["bike_count"],
                    row["bus_count"],
                    row["truck_count"],
                    row["vehicle_count"],
                    row["avg_speed"],
                    row["traffic_state"],
                    row["congestion"]
                )
            )

        conn.commit()
        print(f"Batch {batch_id} enregistré dans PostgreSQL ✅")

    except Exception as e:
        if conn:
            conn.rollback()
        print("Erreur PostgreSQL :", e)

    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

# Lancement du streaming
query = (
    result_df.writeStream
    .outputMode("append")
    .foreachBatch(write_to_postgres)
    .start()
)

# Garder le programme actif
query.awaitTermination()