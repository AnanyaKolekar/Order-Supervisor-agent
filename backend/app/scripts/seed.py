import asyncio

from sqlalchemy import select

from app.core.logging import setup_logging
from app.database.session import async_session_factory
from app.models import Order, Supervisor, WakePolicy
from app.schemas import AVAILABLE_TOOLS

SAMPLE_SUPERVISOR = {
    "name": "Default Order Supervisor",
    "description": "Production-ready supervisor for e-commerce order lifecycle management",
    "base_prompt": (
        "You are an AI Order Supervisor responsible for monitoring e-commerce orders. "
        "Your goals: ensure timely delivery, handle payment issues, respond to customer concerns, "
        "escalate when necessary, and close workflows when orders are complete. "
        "Be proactive but respectful of customer communication preferences."
    ),
    "default_wake_policy": WakePolicy.BALANCED,
    "available_tools": AVAILABLE_TOOLS,
    "llm_model": "llama-3.3-70b-versatile",
    "temperature": 0.3,
    "aggressiveness": 5,
}


async def seed() -> None:
    setup_logging()
    async with async_session_factory() as session:
        existing = await session.scalar(select(Supervisor).limit(1))
        if existing:
            print("Seed data already exists, skipping.")
            return

        supervisor = Supervisor(**SAMPLE_SUPERVISOR)
        session.add(supervisor)

        sample_order = Order(
            external_id="ORD-2024-001",
            customer_name="Jane Smith",
            customer_email="jane@example.com",
            order_total=149.99,
            order_status="created",
            metadata_json={"items": [{"sku": "WIDGET-01", "qty": 2}], "shipping": "standard"},
        )
        session.add(sample_order)

        await session.commit()
        print(f"Seeded supervisor: {supervisor.name}")
        print(f"Seeded sample order: {sample_order.external_id}")


if __name__ == "__main__":
    asyncio.run(seed())
