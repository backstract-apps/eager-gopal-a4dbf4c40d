

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-f0c2420f6bf9468883280cd6f9c46a24-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA1NTg0NjQsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU5MThkLWZkMDEtNzM4OS04YzBmLWMxZmZhY2M2NzVlNCJdfSwicnciOnsibnMiOlsiMDE5ZTkxOGQtZmQwMS03Mzg5LThjMGYtYzFmZmFjYzY3NWU0Il19fSwicmlkIjoiNDFhM2Q5MjItMDVmMC00MjFhLTkyMDctMGIyNDkwN2ZmNjdkIn0.ouN4NpcwGF5XHMx0NqliZ0nzczbaJgvIBfVcJUyH8x-yTPbAm2YW37fI6bOTE6-jD07VPCaTrXPD3_WTjWkjDQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

