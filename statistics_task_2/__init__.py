import azure.functions as func
import pyodbc
import json
import os
import datetime
from decimal import Decimal  # <-- Add this import

def main(req: func.HttpRequest) -> func.HttpResponse:
    try:
        conn = pyodbc.connect(os.environ["SqlConnectionString"])
        cur = conn.cursor()

        cur.execute("""
            SELECT TOP 20 *
            FROM dbo.SensorStats
            ORDER BY BatchTime DESC, SensorID ASC
        """)
        cols = [d[0] for d in cur.description]
        rows = [dict(zip(cols, row)) for row in cur.fetchall()]
        cur.close()
        conn.close()

        # Convert datetime and Decimal objects for JSON serialization
        for r in rows:
            for k, v in r.items():
                if isinstance(v, (datetime.datetime, datetime.date)):
                    r[k] = v.isoformat()
                elif isinstance(v, Decimal):
                    r[k] = float(v)

        return func.HttpResponse(
            json.dumps(rows, indent=2),
            mimetype="application/json",
            status_code=200
        )

    except Exception as e:
        return func.HttpResponse(
            f"Error fetching statistics: {e}",
            status_code=500
        )
