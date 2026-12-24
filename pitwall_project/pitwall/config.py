from pathlib import Path
import os


HOST = "127.0.0.1"


PORT = 8000


DEMO_EMAIL = "fan@pitwall.com"


DEMO_PASSWORD = "f1fan123"


POINTS_BY_POSITION = {1:25, 2:18, 3:15, 4:12, 5:10, 6:8, 7:6, 8:4, 9:2, 10:1}


SESSION_DAYS = 7


ROOT = Path(__file__).resolve().parent.parent


# SQL Server instance name, as shown in the SSMS Connect window.
# Set it to "" to go back to the SQLite file.
SQL_SERVER = os.environ.get("PITWALL_SQL_SERVER", r"localhost")
SQL_DATABASE = "Pitwall"
DB_PATH = ROOT / "data" / "pitwall.db"


# Second password for the admin pages. Override with the PITWALL_ADMIN_PASSWORD environment variable.


ADMIN_PAGE_PASSWORD = os.environ.get("PITWALL_ADMIN_PASSWORD", "Race@2027")
