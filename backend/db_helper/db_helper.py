from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from models import Base
from config import settings


class DbHelper:
    def __init__(self, async_url, echo: bool = False):
        self.engine = create_async_engine(url=async_url, echo=echo)
        self.session = async_sessionmaker(
            bind=self.engine,
            autoflush=False,
            expire_on_commit=False,
        )

    async def get_db(self) -> AsyncGenerator[AsyncSession]:
        async with self.session() as db:
            yield db

    async def create_database(self):
        async with self.engine.begin() as session:
            await session.run_sync(Base.metadata.create_all)


db_helper = DbHelper(
    async_url=settings.database_async_url,
    echo=True,
)
