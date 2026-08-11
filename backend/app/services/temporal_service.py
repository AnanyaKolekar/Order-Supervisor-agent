from temporalio.client import Client

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class TemporalService:
    _client: Client | None = None

    async def get_client(self) -> Client:
        if self._client is None:
            self._client = await Client.connect(
                settings.temporal_server,
                namespace=settings.temporal_namespace,
            )
        return self._client

    async def start_workflow(
        self,
        workflow_id: str,
        run_id: str,
        supervisor_config: dict,
        order_data: dict,
    ) -> str:
        from app.workflows.order_supervisor import OrderSupervisorWorkflow

        client = await self.get_client()
        handle = await client.start_workflow(
            OrderSupervisorWorkflow.run,
            args=[run_id, supervisor_config, order_data],
            id=workflow_id,
            task_queue=settings.task_queue,
        )
        logger.info("temporal_workflow_started", workflow_id=workflow_id)
        return handle.id

    async def signal_workflow(self, workflow_id: str, signal_name: str, payload: dict) -> None:
        client = await self.get_client()
        handle = client.get_workflow_handle(workflow_id)
        await handle.signal(signal_name, payload)
        logger.info("temporal_signal_sent", workflow_id=workflow_id, signal=signal_name)

    async def terminate_workflow(self, workflow_id: str, reason: str) -> None:
        client = await self.get_client()
        handle = client.get_workflow_handle(workflow_id)
        await handle.terminate(reason)
        logger.info("temporal_workflow_terminated", workflow_id=workflow_id)
