from db import SessionLocal, Base, engine
from models import User, Item
from auth import hash_password

Base.metadata.create_all(bind=engine)
db = SessionLocal()

seller = User(username="seller1", password_hash=hash_password("1234"), role="seller")
client = User(username="client1", password_hash=hash_password("1234"), role="client")

db.add_all([seller, client])
db.commit()

item = Item(
    name="Audífonos",
    description="Bluetooth",
    price_cents=2500,
    stock=10,
    seller_id=seller.id
)

db.add(item)
db.commit()

print("Datos de prueba creados")
