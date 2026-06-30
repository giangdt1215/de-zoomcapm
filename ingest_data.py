#!/usr/bin/env python
# coding: utf-8

# In[28]:

import click
import pandas as pd
from sqlalchemy import create_engine
from tqdm.auto import tqdm

# In[29]:


dtype = {
    "VendorID": "Int64",
    "passenger_count": "Int64",
    "trip_distance": "float64",
    "RatecodeID": "Int64",
    "store_and_fwd_flag": "string",
    "PULocationID": "Int64",
    "DOLocationID": "Int64",
    "payment_type": "Int64",
    "fare_amount": "float64",
    "extra": "float64",
    "mta_tax": "float64",
    "tip_amount": "float64",
    "tolls_amount": "float64",
    "improvement_surcharge": "float64",
    "total_amount": "float64",
    "congestion_surcharge": "float64"
}

parse_dates = [
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime"
]

# In[30]:
@click.command()
@click.option('--year', help='Year of the data to ingest', type=int, required=True)
@click.option('--month', help='Month of the data to ingest', type=int, required=True)
@click.option('--pg-user', help='Postgres username', type=str, default='root')
@click.option('--pg-pass', help='Postgres password', type=str, default='root')
@click.option('--pg-host', help='Postgres host', type=str, default='localhost')
@click.option('--pg-port', help='Postgres port', type=int, default=5432)
@click.option('--pg-db', help='Postgres database name', type=str, default='ny_taxi')
@click.option('--target-table', help='Target table name in Postgres', type=str, default='yellow_taxi_data')
@click.option('--chunk-size', help='Number of rows to process at a time', type=int, default=100000)
def run(pg_user, pg_pass, pg_host, pg_port, pg_db, year, month, target_table, chunk_size):

    # pg_user = 'root'
    # pg_pass = 'root'
    # pg_host = 'localhost'
    # pg_port = 5432
    # pg_db = 'ny_taxi'

    # year = 2021
    # month = 1

    # chunk_size = 100000

    engine = create_engine(f'postgresql://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}')

    # target_table = 'yellow_taxi_data'

    prefix = 'https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/'
    url = prefix + f'yellow_tripdata_{year}-{month:02d}.csv.gz'

    df_iter = pd.read_csv(
        url,
        dtype=dtype,
        parse_dates=parse_dates,
        iterator=True,
        chunksize=chunk_size,
    )

    first = True

    for df_chunk in tqdm(df_iter):
        if first:
            # Create table schema (no data)
            df_chunk.head(0).to_sql(name=target_table, con=engine, if_exists="replace")
            first = False
            print("Table created")

        # Insert chunk
        df_chunk.to_sql(name=target_table, con=engine, if_exists='append')

        print("Inserted:", len(df_chunk))


if __name__ == "__main__":
    run()
