import asyncio  # Importar asyncio
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, Response
from contextlib import asynccontextmanager
import httpx
from asyncio import to_thread
from mongodb import get_database
from consumers.rabbit_consumer import start_rabbit_consumer
from config import config
from logger import get_logger
import uvicorn

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    logger.info("Application startup.")
    
    # Ejecutar start_rabbit_consumer en un hilo separado
    await to_thread(start_rabbit_consumer)
    
    yield  # Mantener la aplicación en ejecución mientras las tareas están activas
    
    logger.info("Application shutdown.")

app = FastAPI(lifespan=lifespan)
app.prefix = "/api/v1"  # Set the prefix to /api
logger = get_logger("gateway")
db = get_database()
# Always set: the service does not start without it
VALID_TOKEN = config["secrets"]["X_TOKEN"]


# Only these headers reach the services: cookies and other browser headers stay here
FORWARDED_HEADERS = ("authorization", "content-type", "accept")


@app.middleware("http")
async def validate_token(request: Request, call_next):
    if request.headers.get("X-TOKEN") != VALID_TOKEN:
        return JSONResponse({"detail": "Invalid X-TOKEN"}, status_code=401)
    return await call_next(request)


@app.api_route("/api/v1/{service}/{path:path}", methods=["GET", "POST", "PATCH", "PUT", "DELETE"])
async def proxy_request(service: str, path: str, request: Request):
    service_info = db["gateway"].find_one({"code": service})
    if not service_info:
        raise HTTPException(status_code=404, detail=f"Service {service} not found")

    headers = {name: value for name, value in request.headers.items() if name.lower() in FORWARDED_HEADERS}
    try:
        async with httpx.AsyncClient() as client:
            response = await client.request(
                method=request.method,
                url=f"{service_info['host']}/{path}",
                headers=headers,
                content=await request.body(),
                params=request.query_params,
            )
    except httpx.HTTPError:
        logger.error("Service %s did not answer", service)
        raise HTTPException(status_code=502, detail=f"Service {service} is not available")

    # Same status, type and body as the service: a 403 or a 404 must not arrive as 200
    return Response(
        content=response.content,
        status_code=response.status_code,
        media_type=response.headers.get("content-type"),
    )

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=config["api"]["port"], reload=True)
