from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from contextlib import asynccontextmanager
from logger import get_logger
from middleware.auth_middleware import AuthMiddleware  # Import the middleware
from mongo import MongoDB
import asyncio  # Importar asyncio
from config import config
import uvicorn
from producers.gateway import publish_to_exchange  # Importar la función
from controller.users import router as user_router  # Updated import path

logger = get_logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    logger.info("Application startup.")
    
    # Crear índices únicos
    await MongoDB.initialize_database()
    await MongoDB.create_indexes()
    
    # Ejecutar ambas funciones en paralelo
    #fixtures_players_statistics_task = asyncio.create_task(consume_fixtures_players_statistics())
    publish_to_exchange_task = asyncio.create_task(publish_to_exchange())  # Nueva tarea
    
    yield  # Mantener la aplicación en ejecución mientras las tareas están activas
    
    # Shutdown logic
    #fixtures_players_statistics_task.cancel()
    publish_to_exchange_task.cancel()  # Cancelar la nueva tarea
    
    logger.info("Application shutdown.")
app = FastAPI(lifespan=lifespan)

# Add the AuthMiddleware and specify the URIs to protect
protected_uris = ["/oauth", "/login/google", "/login/facebook"]
app.add_middleware(AuthMiddleware, protected_uris=protected_uris)

@app.exception_handler(ValidationError)
async def validation_exception_handler(request: Request, exc: ValidationError):
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "body": exc.body},
    )
app.include_router(user_router)  # Add the user router

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=config["api"]["port"], reload=True)