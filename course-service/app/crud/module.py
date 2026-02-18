"""
CRUD operations for Module model
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from app.models.module import Module
from app.schemas.module import ModuleCreate, ModuleUpdate


async def create_module(db: AsyncSession, module_data: ModuleCreate, course_id: int) -> Module:
    """Create a new module"""
    module = Module(
        **module_data.model_dump(),
        course_id=course_id
    )
    db.add(module)
    await db.commit()
    await db.refresh(module)
    return module


async def get_module_by_id(db: AsyncSession, module_id: int) -> Optional[Module]:
    """Get module by ID"""
    result = await db.execute(
        select(Module).where(Module.id == module_id)
    )
    return result.scalar_one_or_none()


async def get_modules_by_course(db: AsyncSession, course_id: int) -> List[Module]:
    """Get all modules for a course"""
    result = await db.execute(
        select(Module)
        .where(Module.course_id == course_id)
        .order_by(Module.order)
    )
    return list(result.scalars().all())


async def update_module(
    db: AsyncSession,
    module: Module,
    module_data: ModuleUpdate
) -> Module:
    """Update module fields"""
    update_data = module_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(module, field, value)

    await db.commit()
    await db.refresh(module)
    return module


async def delete_module(db: AsyncSession, module: Module) -> None:
    """Delete a module"""
    await db.delete(module)
    await db.commit()
