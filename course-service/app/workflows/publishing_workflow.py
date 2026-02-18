"""
Course Publishing Workflow - Temporal Workflow Definition

Implements Saga pattern with compensation for course publishing.
Workflow must be deterministic (no direct I/O, delegate to activities).
RETRY POLICY IMPLEMENTED HERE ALSO

"""
from temporalio import workflow
from temporalio.common import RetryPolicy
from dataclasses import dataclass
from typing import List, Optional
from datetime import timedelta

# Import activity functions
with workflow.unsafe.imports_passed_through():
    from app.workflows.publishing_activities import (
        validate_course_content,
        update_course_status,
        chunk_course_content,
        generate_embeddings,
        publish_course_event,
        update_cache,
        compensate_course_status,
        compensate_cache,
        ValidationResult,
        ChunkResult,
        EmbeddingResult
    )


@dataclass
class PublishingWorkflowInput:
    """Input for course publishing workflow"""
    course_id: int
    instructor_id: int


@dataclass
class PublishingWorkflowResult:
    """Output of course publishing workflow"""
    success: bool
    course_id: int
    status: str
    errors: List[str]
    module_count: int = 0
    lesson_count: int = 0


@workflow.defn
class CoursePublishingWorkflow:
    """
    Course Publishing Workflow with Saga Compensation Pattern

    Steps:
    1. Validate course content → if invalid, return immediately
    2. Update status to PUBLISHING
    3. Chunk content (placeholder for Week 3)
    4. Generate embeddings (placeholder for Week 3)
    5. Publish Kafka event
    6. Update cache
    7. Update status to READY

    On exception: call _compensate() to rollback in reverse order
    """

    def __init__(self):
        self.executed_steps: List[str] = []
        self.original_status: str = "DRAFT"
        self.course_data: Optional[dict] = None

    @workflow.run
    async def run(self, input: PublishingWorkflowInput) -> PublishingWorkflowResult:
        """
        Main workflow execution
        """
        workflow.logger.info(
            f"Starting course publishing workflow for course_id={input.course_id}"
        )

        errors: List[str] = []

        try:
            # Step 1: Validate course content
            workflow.logger.info("Step 1: Validating course content")
            validation: ValidationResult = await workflow.execute_activity(
                validate_course_content,
                input.course_id,
                start_to_close_timeout=timedelta(seconds=30),
                retry_policy=RetryPolicy(
                    initial_interval=timedelta(seconds=1),
                    maximum_attempts=3,
                    backoff_coefficient=2.0
                )
            )

            if not validation.is_valid:
                workflow.logger.error(f"Validation failed: {validation.message}")
                return PublishingWorkflowResult(
                    success=False,
                    course_id=input.course_id,
                    status="DRAFT",
                    errors=[f"Validation failed: {validation.message}"],
                    module_count=validation.module_count,
                    lesson_count=validation.lesson_count
                )

            workflow.logger.info(
                f"Validation passed: {validation.module_count} modules, "
                f"{validation.lesson_count} lessons"
            )

            # Step 2: Update status to PUBLISHING
            workflow.logger.info("Step 2: Updating status to PUBLISHING")
            self.course_data = await workflow.execute_activity(
                update_course_status,
                args=[
                    input.course_id,
                    "PUBLISHING",
                    workflow.info().workflow_id,
                    None
                ],
                start_to_close_timeout=timedelta(seconds=30),
                retry_policy=RetryPolicy(
                    initial_interval=timedelta(seconds=1),
                    maximum_attempts=3,
                    backoff_coefficient=2.0
                )
            )
            self.executed_steps.append("update_status_publishing")
            workflow.logger.info("Status updated to PUBLISHING")

            # Step 3: Chunk content (placeholder for Week 3)
            workflow.logger.info("Step 3: Chunking course content (placeholder)")
            chunk_result: ChunkResult = await workflow.execute_activity(
                chunk_course_content,
                input.course_id,
                start_to_close_timeout=timedelta(seconds=60),
                retry_policy=RetryPolicy(
                    initial_interval=timedelta(seconds=1),
                    maximum_attempts=3,
                    backoff_coefficient=2.0
                )
            )
            self.executed_steps.append("chunk_content")
            workflow.logger.info(f"Content chunking complete: {chunk_result.chunk_count} chunks")

            # Step 4: Generate embeddings (placeholder for Week 3)
            workflow.logger.info("Step 4: Generating embeddings (placeholder)")
            embedding_result: EmbeddingResult = await workflow.execute_activity(
                generate_embeddings,
                chunk_result.chunks,
                start_to_close_timeout=timedelta(seconds=120),
                retry_policy=RetryPolicy(
                    initial_interval=timedelta(seconds=1),
                    maximum_attempts=3,
                    backoff_coefficient=2.0
                )
            )
            self.executed_steps.append("generate_embeddings")
            workflow.logger.info(f"Embedding generation complete: {embedding_result.embedding_count} embeddings")

            # Step 5: Publish Kafka event
            workflow.logger.info("Step 5: Publishing course.published event")
            from datetime import datetime
            published_at = datetime.now().isoformat()

            event_published: bool = await workflow.execute_activity(
                publish_course_event,
                args=[
                    input.course_id,
                    input.instructor_id,
                    self.course_data["title"],
                    "READY",
                    published_at
                ],
                start_to_close_timeout=timedelta(seconds=30),
                retry_policy=RetryPolicy(
                    initial_interval=timedelta(seconds=1),
                    maximum_attempts=3,
                    backoff_coefficient=2.0
                )
            )
            self.executed_steps.append("publish_event")
            if event_published:
                workflow.logger.info("Event published successfully")
            else:
                workflow.logger.warning("Event publishing failed (non-blocking)")

            # Step 6: Update cache
            workflow.logger.info("Step 6: Invalidating cache")
            cache_updated: bool = await workflow.execute_activity(
                update_cache,
                input.course_id,
                start_to_close_timeout=timedelta(seconds=30),
                retry_policy=RetryPolicy(
                    initial_interval=timedelta(seconds=1),
                    maximum_attempts=3,
                    backoff_coefficient=2.0
                )
            )
            self.executed_steps.append("update_cache")
            if cache_updated:
                workflow.logger.info("Cache invalidated successfully")
            else:
                workflow.logger.warning("Cache invalidation failed (non-blocking)")

            # Step 7: Update status to READY
            workflow.logger.info("Step 7: Updating status to READY")
            final_course_data = await workflow.execute_activity(
                update_course_status,
                args=[
                    input.course_id,
                    "READY",
                    workflow.info().workflow_id,
                    published_at
                ],
                start_to_close_timeout=timedelta(seconds=30),
                retry_policy=RetryPolicy(
                    initial_interval=timedelta(seconds=1),
                    maximum_attempts=3,
                    backoff_coefficient=2.0
                )
            )
            self.executed_steps.append("update_status_ready")
            workflow.logger.info("Status updated to READY")

            workflow.logger.info(
                f"Course publishing workflow completed successfully for course_id={input.course_id}"
            )

            return PublishingWorkflowResult(
                success=True,
                course_id=input.course_id,
                status="READY",
                errors=[],
                module_count=validation.module_count,
                lesson_count=validation.lesson_count
            )

        except Exception as e:
            workflow.logger.error(f"Workflow failed: {e}")
            errors.append(str(e))

            # Execute compensation (Saga pattern)
            await self._compensate(input.course_id)

            return PublishingWorkflowResult(
                success=False,
                course_id=input.course_id,
                status="DRAFT",
                errors=errors
            )

    async def _compensate(self, course_id: int):
        """
        Compensation logic - rollback executed steps in reverse order
        Implements Saga pattern for distributed transaction rollback
        """
        workflow.logger.warning(f"Starting compensation for course_id={course_id}")
        workflow.logger.info(f"Executed steps to compensate: {self.executed_steps}")

        # Compensate in reverse order
        for step in reversed(self.executed_steps):
            try:
                if step == "update_status_ready":
                    # Status was set to READY, roll back to PUBLISHING
                    workflow.logger.info("Compensating: update_status_ready")
                    await workflow.execute_activity(
                        compensate_course_status,
                        args=[course_id, "PUBLISHING"],
                        start_to_close_timeout=timedelta(seconds=30)
                    )

                elif step == "update_cache":
                    # Cache was updated, clear it
                    workflow.logger.info("Compensating: update_cache")
                    await workflow.execute_activity(
                        compensate_cache,
                        course_id,
                        start_to_close_timeout=timedelta(seconds=30)
                    )

                elif step == "publish_event":
                    # Events are idempotent and can't be "unpublished"
                    # Consumers should handle this via status checks
                    workflow.logger.info("Compensating: publish_event (no action - events are immutable)")

                elif step == "generate_embeddings":
                    # Placeholder - Week 3 will implement cleanup
                    workflow.logger.info("Compensating: generate_embeddings (placeholder)")

                elif step == "chunk_content":
                    # Placeholder - Week 3 will implement cleanup
                    workflow.logger.info("Compensating: chunk_content (placeholder)")

                elif step == "update_status_publishing":
                    # Roll back to DRAFT
                    workflow.logger.info("Compensating: update_status_publishing")
                    await workflow.execute_activity(
                        compensate_course_status,
                        args=[course_id, self.original_status],
                        start_to_close_timeout=timedelta(seconds=30)
                    )

            except Exception as e:
                workflow.logger.error(f"Compensation failed for step {step}: {e}")
                # Continue with other compensation steps even if one fails

        workflow.logger.warning(f"Compensation completed for course_id={course_id}")
