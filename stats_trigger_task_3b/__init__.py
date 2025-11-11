import os
import logging
import datetime
import pyodbc
from collections import defaultdict
from statistics import mean

def main(mytimer):
    try:
        conn = pyodbc.connect(os.environ["SqlConnectionString"])
        cur = conn.cursor()

        # 1️⃣ Read last processed CT version
        cur.execute("SELECT LastSyncVersion FROM dbo.ProcessStateCT WHERE Id = 1;")
        last_version = cur.fetchone()[0]

        # 2️⃣ Get current version
        cur.execute("SELECT CHANGE_TRACKING_CURRENT_VERSION();")
        current_version = cur.fetchone()[0]

        if current_version == last_version:
            logging.info(f"[3b] No new data (Last={last_version}, Current={current_version})")
            cur.close(); conn.close()
            return

        # 3️⃣ Fetch only new or updated rows
        cur.execute("""
            SELECT sd.SensorID, sd.Temperature, sd.Wind, sd.Humidity, sd.CO2
            FROM CHANGETABLE(CHANGES dbo.SensorData, ?) AS ct
            JOIN dbo.SensorData sd ON sd.RecordID = ct.RecordID
            WHERE ct.SYS_CHANGE_OPERATION IN ('I','U')
              AND ct.SYS_CHANGE_VERSION > ?
              AND ct.SYS_CHANGE_VERSION <= ?
        """, (last_version, last_version, current_version))
        rows = cur.fetchall()
        if not rows:
            cur.execute("UPDATE dbo.ProcessStateCT SET LastSyncVersion=? WHERE Id=1;", (current_version,))
            conn.commit()
            cur.close(); conn.close()
            return

        # 4️⃣ Aggregate by sensor
        agg = defaultdict(lambda: {"t": [], "w": [], "h": [], "c": []})
        for sid, t, w, h, c in rows:
            agg[sid]["t"].append(t)
            agg[sid]["w"].append(w)
            agg[sid]["h"].append(h)
            agg[sid]["c"].append(c)

        # 5️⃣ Insert summaries into SensorStats
        now = datetime.datetime.utcnow()
        for sid, vals in agg.items():
            cur.execute("""
                INSERT INTO dbo.SensorStats
                (BatchTime, SensorID,
                 MinTemp, MaxTemp, AvgTemp,
                 MinWind, MaxWind, AvgWind,
                 MinHumidity, MaxHumidity, AvgHumidity,
                 MinCO2, MaxCO2, AvgCO2)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                now, sid,
                min(vals["t"]), max(vals["t"]), round(mean(vals["t"]), 2),
                min(vals["w"]), max(vals["w"]), round(mean(vals["w"]), 2),
                min(vals["h"]), max(vals["h"]), round(mean(vals["h"]), 2),
                min(vals["c"]), max(vals["c"]), round(mean(vals["c"]), 2)
            ))

        # 6️⃣ Advance checkpoint
        cur.execute("UPDATE dbo.ProcessStateCT SET LastSyncVersion=? WHERE Id=1;", (current_version,))
        conn.commit()
        cur.close(); conn.close()

        logging.info(f"[3b] Processed {len(rows)} new readings for {len(agg)} sensors. CT {last_version}->{current_version}")
    except Exception as e:
        logging.error(f"[3b] ERROR: {e}")
