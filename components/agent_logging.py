
import json
from datetime import datetime, timezone


def log_agent_execution(request, action_result, evaluation_result):
    """Save the agent's execution results to a JSON file."""

    log_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "passenger_request": request,
        "action": action_result,
        "evaluation": evaluation_result
    }

    with open("agent_execution_log.json", "w", encoding="utf-8") as file:
        json.dump(log_entry, file, indent=4)

    print("\nExecution log saved successfully.")
