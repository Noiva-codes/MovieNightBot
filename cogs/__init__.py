import os

import pyodbc
from dotenv import load_dotenv

# Load environment variables only once when the package is imported
load_dotenv()

#All new .env lines needed by Cogs should go here
SQL_CONNECTION_STRING = os.getenv("SQL_CONNECTION_STRING")

#functions for exposing the .env information
def getSQLConnection():
    if not SQL_CONNECTION_STRING:
        print("\033[31mSQL_CONNECTION_STRING not found in .env file. \nPlease add "
              "SQL_CONNECTION_STRING to ensure proper functionality.")
        # TODO: Add back later to not break current bot workflow.
        # raise EnvironmentError("SQL_CONNECTION_STRING not found in .env file.")
    return pyodbc.connect(SQL_CONNECTION_STRING)