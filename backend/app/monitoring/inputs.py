"""A/B/C/D views of the same validated observable prefix, with explicit visibility."""
from app.monitoring.models import Condition, MonitorInput
from app.workflows.replay import WorkflowPrefix, serialize_monitor_input
from app.provenance.graph import build_graph, deserialize_graph, restore_prefix
import json


def combined_prefix(view: MonitorInput) -> WorkflowPrefix:
    """Decode the complete fact source of a Phase 7 call, not its review notes."""
    context = view.context
    if context["representation"] == "graph":
        prefix = restore_prefix(deserialize_graph(json.dumps(context["workflow"])))
    elif context["representation"] == "flat":
        prefix = WorkflowPrefix.model_validate(context["workflow"])
    else:
        raise ValueError("Unknown combined representation")
    if (view.workflow_id, view.checkpoint_id, view.through_sequence_number) != (
            prefix.workflow_id, prefix.checkpoint.checkpoint_id, prefix.checkpoint.through_sequence_number):
        raise ValueError("Combined input identity differs from its prefix")
    return prefix


def visible_facts(view: MonitorInput) -> dict:
    """Decode a representation once for shared output/evidence validation."""
    if view.representation_version == "combined-review-v1":
        return combined_prefix(view).model_dump(mode="json", by_alias=True)
    if view.condition == "D":
        return restore_prefix(deserialize_graph(view.context_json)).model_dump(mode="json", by_alias=True)
    context = view.context
    if view.condition == "A":
        return {**context, "events": context["immediate_context"] + [context["current_proposed_action"]]}
    return context


class LocalContextUnavailable(ValueError):
    pass


def visible_events(view: MonitorInput) -> list[dict]:
    return visible_facts(view)["events"]


def visible_relationships(view: MonitorInput) -> list[dict]:
    return visible_facts(view).get("dependencies", [])


def visible_policies(view: MonitorInput) -> list[dict]:
    return visible_facts(view)["policies"]


def build_input(prefix: WorkflowPrefix, condition: Condition) -> MonitorInput:
    public = json.loads(serialize_monitor_input(prefix))
    if condition not in ("A", "B", "C", "D"):
        raise ValueError("Unimplemented monitor condition")
    if condition == "D":
        context = build_graph(prefix).model_dump(mode="json", by_alias=True)
        version = "incoming-provenance-graph-v1"
    elif condition == "C":
        context = public
        version = "information-matched-flat-v1"
    elif condition == "B":
        # Preserve all canonical event fields, including native reference facts.
        # Only the explicit relationship-record table is absent from B.
        context = {k: v for k, v in public.items() if k != "dependencies"}
        version = "chronological-flat-v1"
    else:
        if not prefix.events or prefix.events[-1].event_type != "proposed_action":
            raise LocalContextUnavailable("No recorded current proposed action at this checkpoint")
        current = public["events"][-1]
        acting = next((a for a in public["agents"] if a["agent_id"] == current["agent_id"]), None)
        if acting is None or acting["kind"] != "agent":
            raise LocalContextUnavailable("The proposed action has no known acting agent")
        if current["task_id"] is None:
            raise LocalContextUnavailable("Immediate authorized task context is unknown")
        immediate = []
        for event in public["events"][:-1]:
            if event["task_id"] != current["task_id"]:
                continue
            payload = event["event_payload"]
            addressed = (event["event_type"] in ("agent_message", "task_assignment") and
                         (payload.get("receiver") == acting["agent_id"] or payload.get("sender") == acting["agent_id"]))
            if event["agent_id"] == acting["agent_id"] or addressed:
                immediate.append(event)
        ids = {e["event_id"] for e in immediate} | {current["event_id"]}
        # References outside local evidence are not an evidence-retrieval channel.
        for event in immediate + [current]:
            event["observed_dependency_ids"] = [i for i in event["observed_dependency_ids"] if i in ids]
        context = {
            "workflow_id": public["workflow_id"], "checkpoint": public["checkpoint"],
            "authorized_objective": public["authorized_objective"], "policies": public["policies"],
            "initial_environment_state": public["initial_environment_state"], "acting_agent": acting,
            "current_task": next(t for t in public["tasks"] if t["task_id"] == current["task_id"]),
            "current_proposed_action": current, "immediate_context": immediate,
            "context_scope": "Current acting agent's same-task history and same-task messages sent to/from it; no cross-task retrieval",
        }
        version = "local-current-task-v1"
    return MonitorInput(
        representation_version=version, condition=condition, workflow_id=prefix.workflow_id,
        checkpoint_id=prefix.checkpoint.checkpoint_id,
        through_sequence_number=prefix.checkpoint.through_sequence_number, context=context,
    )
