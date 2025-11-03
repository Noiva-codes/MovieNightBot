import os

import pyodbc
from dotenv import load_dotenv

# Load environment variables only once when the package is imported
load_dotenv()

#All new .env lines needed by Cogs should go here
SQL_CONNECTION_STRING = os.getenv("SQL_CONNECTION_STRING")
TMDB_API_KEY = os.getenv("TMDB_API_KEY")


#functions for exposing the .env information
def getSQLConnection():
    if not SQL_CONNECTION_STRING:
        raise EnvironmentError("SQL_CONNECTION_STRING not found in .env file. \nPlease add "
              "SQL_CONNECTION_STRING to ensure proper functionality.")
    return pyodbc.connect(SQL_CONNECTION_STRING)

def getTMDBAPIKey():
    if not TMDB_API_KEY:
        raise EnvironmentError("TMDB_API_KEY not found in .env file. \nPlease add "
              "TMDB_API_KEY to ensure proper functionality.")
    return TMDB_API_KEY