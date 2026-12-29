from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from dependencies import get_session, verify_token
from schemas import OrderSchema, ItemSchema, OrderResponseSchema
from models import Order, User, Item
from typing import List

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

@order_router.post("/order/remove/{item_id}")
async def remove_item(item_id: int, session: Session = Depends(get_session), user: User = Depends(verify_token)):
    order_item = session.query(Item).filter(Item.id==item_id).first()

    if not order_item:
        raise HTTPException(status_code=400, detail="Item inexistente.")
    
    order = session.query(Order).filter(Order.id==order_item.order).first()
    
    if not user.admin and user.id != order.user:
        raise HTTPException(status_code=401, detail="Acesso/ação não autorizado.")

    session.delete(order_item)
    order.calculate_price()
    session.commit()

    return {
        "Mensagem": "Item removido com sucesso.",
        "Quantidade de Itens no Pedido": len(order.items),
        "Pedido": order
    }

@order_router.post("/order/complete/{order_id}")
async def complete_order(order_id: int, session: Session = Depends(get_session), user: User = Depends(verify_token)):
    order = session.query(Order).filter(Order.id==order_id).first()

    if not order:
        raise HTTPException(status_code=400, detail="Pedido inexistente.")
    elif not user.admin and user.id != order.user:
        raise HTTPException(status_code=401, detail="Acesso/ação não autorizado.")

    order.status = "FINALIZADO"
    session.commit()

    return {
        "Mensagem": f"Pedido número: {order.id} finalizado com sucesso.",
        "Pedido": order
    }

@order_router.get("/order/{order_id}")
async def show_order(order_id: int, session: Session = Depends(get_session), user: User = Depends(verify_token)):
    order = session.query(Order).filter(Order.id==order_id).first()

    if not order:
        raise HTTPException(status_code=400, detail="Pedido inexistente.")
    elif not user.admin and user.id != order.user:
        raise HTTPException(status_code=401, detail="Acesso/ação não autorizado.")

    return {
        "Quantidade Itens Pedido": len(order.items),
        "Pedido": order
    }

@order_router.get("/list/user-orders", response_model=List[OrderResponseSchema])
async def user_orders_list(session: Session = Depends(get_session), user: User = Depends(verify_token)):
    orders = session.query(Order).filter(Order.user==user.id).all()

    return orders