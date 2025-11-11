import os
import json
import random
import azure.functions as func
import pyodbc

def main(req: func.HttpRequest) -> func.HttpResponse:
    try:
        num_sensors = int(req.params.get("num_sensors", 20))
        num_records = int(req.params.get("num_records", 1))
        data = []

        # Get connection string from App Settings
        conn_str = os.environ["SqlConnectionString"]
        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()

        # Generate and insert random readings
        for sensor_id in range(1, num_sensors + 1):
            for _ in range(num_records):
                temperature = random.randint(5, 18)
                wind = random.randint(12, 24)
                humidity = random.randint(30, 60)
                co2 = random.randint(400, 1600)

                cursor.execute("""
                    INSERT INTO dbo.SensorData (SensorID, Temperature, Wind, Humidity, CO2)
                    VALUES (?, ?, ?, ?, ?)
                """, sensor_id, temperature, wind, humidity, co2)

                data.append({
                    "SensorID": sensor_id,
                    "Temperature": temperature,
                    "Wind": wind,
                    "Humidity": humidity,
                    "CO2": co2
                })

        conn.commit()
        cursor.close()
        conn.close()

        return func.HttpResponse(
            json.dumps(data, indent=2),
            mimetype="application/json",
            status_code=200
        )

    except Exception as e:
        return func.HttpResponse(
            f"❌ Error inserting data: {e}",
            status_code=500
        )
