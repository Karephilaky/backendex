from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from db import Base, engine, get_db
from models import User, Item, Order
from schemas import UserCreate, ItemCreate, OrderCreate
from auth import hash_password, verify_password, create_token, get_current_user
from fastapi.security import OAuth2PasswordRequestForm

# 🔥 CREA LAS TABLAS
Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    new_user = User(
        username=user.username,
        password_hash=hash_password(user.password),
        role=user.role
    )
    db.add(new_user)
    db.commit()
    return {"msg": "Usuario creado"}

@app.post("/login")
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.username == form.username).first()
    if not user or not verify_password(form.password, user.password_hash):
        raise HTTPException(401, "Credenciales incorrectas")
    return {"access_token": create_token(user)}

@app.post("/items")
def create_item(
    item: ItemCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if user.role != "seller":
        raise HTTPException(403)
    new_item = Item(**item.dict(), seller_id=user.id)
    db.add(new_item)
    db.commit()
    return {"msg": "Item creado"}

@app.get("/items")
def list_items(db: Session = Depends(get_db)):
    return db.query(Item).all()

@app.post("/orders")
def create_order(
    order: OrderCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if user.role != "client":
        raise HTTPException(403)

    item = db.get(Item, order.item_id)
    if item.stock < order.quantity:
        raise HTTPException(400, "Stock insuficiente")

    item.stock -= order.quantity
    new_order = Order(**order.dict(), client_id=user.id)
    db.add(new_order)
    db.commit()
    return {"msg": "Pedido creado"}

@app.get("/seller/orders")
def seller_orders(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if user.role != "seller":
        raise HTTPException(403)

    return (
        db.query(Order)
        .join(Item)
        .filter(Item.seller_id == user.id)
        .all()
    )

@app.get("/client/orders")
def get_client_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return (
        db.query(Order)
        .filter(Order.client_id == current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )
