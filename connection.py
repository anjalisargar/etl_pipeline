import pandas as pd
# for logging
import logging
import os
#to move the old CSV from active_data/ to archive_data/.
import shutil
import datetime
#this will help you to connect your database server to other sources
from sqlalchemy import create_engine
#We use it to safely escape special characters (like @, #, :, /) in URLs or connection strings.
import urllib.parse
# Configure logging
logging.basicConfig(
    filename="pipeline.log",           
    level=logging.INFO,                
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def get_engine():
    password = urllib.parse.quote("Anjali@2812")
    engine = create_engine(f"mysql+mysqlconnector://root:{password}@localhost:3306/emp")
    return engine

def extract_data(engine):
    query = "SELECT * FROM emp_data"
    df = pd.read_sql(query, engine)
    logging.info("Data extracted from emp_data table.")
    return df

def transform_data(df):
    df = df.drop_duplicates()
    df.columns = [col.strip().lower() for col in df.columns]
    logging.info("Data transformed (duplicates removed, columns cleaned).")
    return df


def load_data(df):    
    os.makedirs("active_data", exist_ok=True)
    os.makedirs("archive_data", exist_ok=True)
       
    timestamp = datetime.datetime.now().strftime("%Y_%m_%d_%H_%M")
    active_file = f"active_data/emp_data_clean_{timestamp}.csv"

    for file in os.listdir("active_data"):
        old_file = os.path.join("active_data", file)
        archive_file = os.path.join("archive_data", file)
        shutil.move(old_file, archive_file)
        logging.info(f"Archived old file to {archive_file}")
        print(f"📦 Archived old file to {archive_file}")

    df.to_csv(active_file, index=False)
    logging.info(f"New active file saved to {active_file}")
    print(f"✅ New active file saved to {active_file}")

def run_pipeline():
    try:
        logging.info("*******Pipeline starte*******")
        
        engine = get_engine()
        df = extract_data(engine)
        df = transform_data(df)
        load_data(df)
        
        logging.info("Pipeline completed successfully ✅")
    except Exception as e:
        logging.error(f"Pipeline failed ❌ - {e}")


if __name__ == "__main__":
    run_pipeline()
