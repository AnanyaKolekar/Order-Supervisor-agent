import asyncio

from temporalio.client import Client
from temporalio.worker import Worker

from app.activities import (
    execute_tool,
    generate_final_report,
    persist_workflow_state,
    run_ai_inference,
)
from app.core.config import settings
from app.core.logging import get_logger, setup_logging
from app.workflows.order_supervisor import OrderSupervisorWorkflow

logger = get_logger(__name__)


async def main() -> None:
    setup_logging()
    logger.info("starting_temporal_worker", server=settings.temporal_server)

    client = await Client.connect(
        settings.temporal_server,
        namespace=settings.temporal_namespace,
    )

    worker = Worker(
        client,
        task_queue=settings.task_queue,
        workflows=[OrderSupervisorWorkflow],
        activities=[
            run_ai_inference,
            execute_tool,
            generate_final_report,
            persist_workflow_state,
        ],
    )

    logger.info("temporal_worker_ready", task_queue=settings.task_queue)
    await worker.run()


if __name__ == "__main__":
    asyncio.run(main())
