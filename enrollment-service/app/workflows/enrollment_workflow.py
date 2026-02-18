"""
Enrollment Processing Workflow - Temporal Workflow Definition

Implements Saga pattern with compensation for enrollment processing.
Designed for high throughput with aggressive retry policy.
"""
from temporalio.common import RetryPolicy
from temporalio import workflow
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from datetime import timedelta

# Import activity functions
with workflow.unsafe.imports_passed_through():
    from app.workflows.enrollment_activities import (
        validate_enrollment,
        check_prerequisites,
        check_capacity,
        initialize_progress,
        emit_enrollment_event,
        send_notification,
        compensate_enrollment_status,
        compensate_progress,
        EnrollmentValidation
    )


@dataclass
class EnrollmentWorkflowInput:
    """Input for enrollment processing workflow"""
    enrollment_id: int
    user_id: int
    course_id: int


@dataclass
class EnrollmentWorkflowResult:
    """Output of enrollment processing workflow"""
    success: bool
    enrollment_id: int
    status: str
    errors: List[str]
    progress_initialized: bool = False


@workflow.defn
class EnrollmentProcessingWorkflow:
    """
    Enrollment Processing Workflow with Saga Compensation Pattern

    Steps:
    1. Validate enrollment exists
    2. Check prerequisites (placeholder)
    3. Check course capacity (placeholder)
    4. Initialize progress records
    5. Emit enrollment.created event
    6. Send notification (placeholder)

    On exception: call _compensate() to rollback in reverse order

    Design: High throughput, aggressive retry policy for resilience
    """

    def __init__(self):
        self.executed_steps: List[str] = []
        self.enrollment_data: Optional[Dict[str, Any]] = None

    @workflow.run
    async def run(self, input: EnrollmentWorkflowInput) -> EnrollmentWorkflowResult:
        """
        Main workflow execution
        """
        workflow.logger.info(
            f"Starting enrollment workflow for enrollment_id={input.enrollment_id}"
        )

        errors: List[str] = []

        try:
            # Step 1: Validate enrollment
            workflow.logger.info("Step 1: Validating enrollment")
            validation: EnrollmentValidation = await workflow.execute_activity(
                validate_enrollment,
                input.enrollment_id,
                start_to_close_timeout=timedelta(seconds=30),
                retry_policy=RetryPolicy(
                    initial_interval=timedelta(seconds=1),
                    maximum_attempts=5,  # Aggressive retry for high throughput
                    backoff_coefficient=2.0
                )
            )

            if not validation.is_valid:
                workflow.logger.error(f"Validation failed: {validation.message}")
                return EnrollmentWorkflowResult(
                    success=False,
                    enrollment_id=input.enrollment_id,
                    status="VALIDATION_FAILED",
                    errors=[f"Validation failed: {validation.message}"]
                )

            self.enrollment_data = validation.enrollment_data
            workflow.logger.info("Enrollment validated successfully")

            # Step 2: Check prerequisites
            workflow.logger.info("Step 2: Checking prerequisites")
            prerequisites_met: bool = await workflow.execute_activity(
                check_prerequisites,
                args=[input.user_id, input.course_id],
                start_to_close_timeout=timedelta(seconds=30),
                retry_policy=RetryPolicy(
                    initial_interval=timedelta(seconds=1),
                    maximum_attempts=3,
                    backoff_coefficient=2.0
                )
            )

            if not prerequisites_met:
                workflow.logger.error("Prerequisites not met")
                return EnrollmentWorkflowResult(
                    success=False,
                    enrollment_id=input.enrollment_id,
                    status="PREREQUISITES_NOT_MET",
                    errors=["User does not meet course prerequisites"]
                )

            self.executed_steps.append("check_prerequisites")
            workflow.logger.info("Prerequisites check passed")

            # Step 3: Check capacity
            workflow.logger.info("Step 3: Checking course capacity")
            has_capacity: bool = await workflow.execute_activity(
                check_capacity,
                input.course_id,
                start_to_close_timeout=timedelta(seconds=30),
                retry_policy=RetryPolicy(
                    initial_interval=timedelta(seconds=1),
                    maximum_attempts=3,
                    backoff_coefficient=2.0
                )
            )

            if not has_capacity:
                workflow.logger.error("Course at capacity")
                return EnrollmentWorkflowResult(
                    success=False,
                    enrollment_id=input.enrollment_id,
                    status="COURSE_FULL",
                    errors=["Course has reached maximum enrollment capacity"]
                )

            self.executed_steps.append("check_capacity")
            workflow.logger.info("Capacity check passed")

            # Step 4: Initialize progress records
            workflow.logger.info("Step 4: Initializing progress records")
            progress_result: Dict[str, Any] = await workflow.execute_activity(
                initialize_progress,
                args=[input.enrollment_id, input.course_id],
                start_to_close_timeout=timedelta(seconds=60),
                retry_policy=RetryPolicy(
                    initial_interval=timedelta(seconds=1),
                    maximum_attempts=5,
                    backoff_coefficient=2.0
                )
            )
            self.executed_steps.append("initialize_progress")
            workflow.logger.info(
                f"Progress initialized: {progress_result.get('progress_count', 0)} records"
            )

            # Step 5: Emit enrollment.created event
            workflow.logger.info("Step 5: Emitting enrollment.created event")
            event_emitted: bool = await workflow.execute_activity(
                emit_enrollment_event,
                args=[
                    input.enrollment_id,
                    input.user_id,
                    input.course_id,
                    self.enrollment_data["enrolled_at"]
                ],
                start_to_close_timeout=timedelta(seconds=30),
                retry_policy=RetryPolicy(
                    initial_interval=timedelta(seconds=1),
                    maximum_attempts=5,
                    backoff_coefficient=2.0
                )
            )
            self.executed_steps.append("emit_event")
            if event_emitted:
                workflow.logger.info("Event emitted successfully")
            else:
                workflow.logger.warning("Event emission failed (non-blocking)")

            # Step 6: Send notification
            workflow.logger.info("Step 6: Sending notification")
            notification_sent: bool = await workflow.execute_activity(
                send_notification,
                args=[input.user_id, input.course_id, input.enrollment_id],
                start_to_close_timeout=timedelta(seconds=30),
                retry_policy=RetryPolicy(
                    initial_interval=timedelta(seconds=1),
                    maximum_attempts=3,
                    backoff_coefficient=2.0
                )
            )
            self.executed_steps.append("send_notification")
            if notification_sent:
                workflow.logger.info("Notification sent successfully")
            else:
                workflow.logger.warning("Notification failed (non-blocking)")

            workflow.logger.info(
                f"Enrollment workflow completed successfully for enrollment_id={input.enrollment_id}"
            )

            return EnrollmentWorkflowResult(
                success=True,
                enrollment_id=input.enrollment_id,
                status="ENROLLED",
                errors=[],
                progress_initialized=progress_result.get("initialized", False)
            )

        except Exception as e:
            workflow.logger.error(f"Workflow failed: {e}")
            errors.append(str(e))

            # Execute compensation (Saga pattern)
            await self._compensate(input.enrollment_id)

            return EnrollmentWorkflowResult(
                success=False,
                enrollment_id=input.enrollment_id,
                status="FAILED",
                errors=errors
            )

    async def _compensate(self, enrollment_id: int):
        """
        Compensation logic - rollback executed steps in reverse order
        Implements Saga pattern for distributed transaction rollback
        """
        workflow.logger.warning(f"Starting compensation for enrollment_id={enrollment_id}")
        workflow.logger.info(f"Executed steps to compensate: {self.executed_steps}")

        # Compensate in reverse order
        for step in reversed(self.executed_steps):
            try:
                if step == "send_notification":
                    # Notifications are informational, no compensation needed
                    workflow.logger.info("Compensating: send_notification (no action)")

                elif step == "emit_event":
                    # Events are immutable and idempotent, consumers handle via status checks
                    workflow.logger.info("Compensating: emit_event (no action)")

                elif step == "initialize_progress":
                    # Delete progress records
                    workflow.logger.info("Compensating: initialize_progress")
                    await workflow.execute_activity(
                        compensate_progress,
                        enrollment_id,
                        start_to_close_timeout=timedelta(seconds=30)
                    )

                elif step == "check_capacity":
                    # Capacity check is read-only, no compensation needed
                    workflow.logger.info("Compensating: check_capacity (no action)")

                elif step == "check_prerequisites":
                    # Prerequisites check is read-only, no compensation needed
                    workflow.logger.info("Compensating: check_prerequisites (no action)")

            except Exception as e:
                workflow.logger.error(f"Compensation failed for step {step}: {e}")
                # Continue with other compensation steps even if one fails

        # Final compensation: mark enrollment as failed
        try:
            workflow.logger.info("Final compensation: marking enrollment as failed")
            await workflow.execute_activity(
                compensate_enrollment_status,
                enrollment_id,
                start_to_close_timeout=timedelta(seconds=30)
            )
        except Exception as e:
            workflow.logger.error(f"Final compensation failed: {e}")

        workflow.logger.warning(f"Compensation completed for enrollment_id={enrollment_id}")
