from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from dependencies import get_session, verify_token
from schemas import OrderSchema
from models import Order, User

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
        raise HTTPException(status_code=400, detail="Pedido não encontrado.")
    elif not user.admin and user.id != order.user:
        raise HTTPException(status_code=401, detail="Cancelamento não autorizado.")

    order.status = "CANCELADO"
    session.commit()

    return {
        "Mensagem": f"Pedido número: {order.id} cancelado com sucesso.",
        "Pedido": order
    }