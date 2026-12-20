from fastapi import APIRouter

order_router = APIRouter(prefix="/order", tags=["order"])

@order_router.get("/")
async def orders():
    "Teste de order auth"
    return {"message": "test order route"}