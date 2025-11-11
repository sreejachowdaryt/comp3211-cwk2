import datetime, logging, random, os
import pyodbc

def main(mytimer):
    try:
        conn_str = os.environ["SqlConnectionString"]
        conn = pyodbc.connect(conn_str)
        cur = conn.cursor()

        for sensor_id in range(1, 21):
            for _ in range(2):
                temperature = random.randint(5, 18)
                wind = random.randint(12, 24)
                humidity = random.randint(30, 60)
                co2 = random.randint(400, 1600)
                cur.execute("""
                    INSERT INTO dbo.SensorData (SensorID, Temperature, Wind, Humidity, CO2)
                    VALUES (?, ?, ?, ?, ?)
                """, sensor_id, temperature, wind, humidity, co2)

        conn.commit()
        cur.close(); conn.close()
        logging.info(f"✅ Timer ran at {datetime.datetime.utcnow()} and inserted new readings.")
    except Exception as e:
        logging.error(f"❌ Error in timer_generate_data: {e}")
