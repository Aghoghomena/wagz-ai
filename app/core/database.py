from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
from app.core.config import settings

# the database engine is the core component that manages the connection to the database
database_engine = create_async_engine(
    settings.DATABASE_URL, 
    echo = settings.ENVIROMENT == "development",
    pool_size=10,
    max_overflow=20,
    )

# The session factory creates individual database sessions
AsyncSessionLocal = async_sessionmaker(
    database_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

## Base class - all models (tables) will inherit from this
Base = declarative_base()
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            raise e
        finally:
            await session.close()

