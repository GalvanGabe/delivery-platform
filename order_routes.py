from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from dependencies import get_session, verify_token
from schemas import OrderSchema, ItemSchema
from models import Order, User, Item

order_router = APIRouter(prefix="/order", tags=["order"], dependencies=[Depends(verify_token)])

@order_router.get("/")
async def orders():
    "Teste de order auth"
    return {"Mensagem": "TESTE PEDIDO"}

@order_router.post("/order")
async def create_order(order_schema: OrderSchema, session: Session = Depends(get_session)):
    new_order = Order(user=order_schema.user)
    session.add(new_order)
    session.commit()
    return {"Mensagem": f"Pedido criado com sucesso. ID do pedido: {new_order.id}"}

@order_router.post("/order/cancel/{order_id}")
async def cancel_order(order_id: int, session: Session = Depends(get_session), user: User = Depends(verify_token)):
    order = session.query(Order).filter(Order.id==order_id).first()

    if not order:
        raise HTTPException(status_code=400, detail="Pedido inexistente.")
    elif not user.admin and user.id != order.user:
        raise HTTPException(status_code=401, detail="Acesso/ação não autorizado.")

    order.status = "CANCELADO"
    session.commit()

    return {
        "Mensagem": f"Pedido número: {order.id} cancelado com sucesso.",
        "Pedido": order
    }

@order_router.get("/list")
async def orders_list(session: Session = Depends(get_session), user: User = Depends(verify_token)):
    if not user.admin:
        raise HTTPException(status_code=401, detail="Acesso/ação não autorizado.")
    else:
        orders = session.query(Order).all()

        return {
            "Pedidos": orders
        }

@order_router.post("/order/add/{order_id}")
async def add_item(order_id: int, item_schema: ItemSchema, session: Session = Depends(get_session), user: User = Depends(verify_token)):
    order = session.query(Order).filter(Order.id==order_id).first()

    if not order:
        raise HTTPException(status_code=400, detail="Pedido inexistente.")
    elif not user.admin and user.id != order.user:
        raise HTTPException(status_code=401, detail="Acesso/ação não autorizado.")

    order_item = Item(item_schema.quantity, item_schema.product, item_schema.price, order_id)
    session.add(order_item)
    order.calculate_price()
    session.commit()

    return {
        "Mensagem": "Item adicionado com sucesso.",
        "Item ID": order_item.id,
        "Preço Pedido": order.amount
    }