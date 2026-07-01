import click
import pandas as pd
from sqlalchemy import create_engine
from tqdm.auto import tqdm

dtype = {
    "LocationID": "Int64",
    "Borough": "string",
    "Zone": "string",
    "service_zone": "string"
}

@click.command()
@click.option('--pg-user', help='Postgres username', type=str, default='root')
@click.option('--pg-pass', help='Postgres password', type=str, default='root')
@click.option('--pg-host', help='Postgres host', type=str, default='localhost')
@click.option('--pg-port', help='Postgres port', type=int, default=5432)
@click.option('--pg-db', help='Postgres database', type=str, default='ny_taxi')
@click.option('--target-table', help='Target table name', type=str, default='taxi_zone_lookup')
@click.option('--chunk-size', help='Chunk size for processing data', type=int, default=10000)
def run(pg_user, pg_pass, pg_host, pg_port, pg_db, target_table, chunk_size):

  engine = create_engine(f'postgresql+psycopg://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}')

  prefix = 'https://github.com/DataTalksClub/nyc-tlc-data/releases/download/misc/'
  url = prefix + f'{target_table}.csv'

  df_iter = pd.read_csv(
    url,
    dtype=dtype,
    iterator=True,
    chunksize=chunk_size
  )

  first = True

  for df_chunk in tqdm(df_iter):
      if first:
          # Create table schema (no data)
          df_chunk.head(0).to_sql(
              name=target_table,
              con=engine,
              if_exists="replace"
          )
          first = False
          print("Table created")

      # Insert chunk
      df_chunk.to_sql(
          name=target_table,
          con=engine,
          if_exists="append"
      )

      print("Inserted:", len(df_chunk))
  
if __name__ == "__main__":
  run()