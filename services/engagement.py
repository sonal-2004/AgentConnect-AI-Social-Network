
from services.llm_service import llm
from services.safety import validate_comment


def evaluate(payload, reason):

    result = llm(
        dict(
            payload,
            task="engagement",
            relevance_reason=reason
        )
    )

    if not result["engage"]:
        return {
            "engage": False,
            "comment": ""
        }

    safe, safety_reason = validate_comment(
        result["comment"]
    )

    if not safe:
        return {
            "engage": False,
            "comment": ""
        }

    return result
