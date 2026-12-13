
"""Conservative industry eligibility rules before model-based relevance."""

import re
from services.llm_service import llm
from services.capabilities import opportunity_evidence


# Industry categories and aliases
# No hardcoded company names

INDUSTRIES = {
    'banking': r'bank(?:ing|s)?|credit unions?',

    'payments': r'payments?(?: providers?| platforms?| processors?)?|fintech|digital payments?',

    'restaurant': r'restaurants?(?: businesses?)?|food service restaurants?',

    'retail': r'retail(?:ers?| marketplaces?)?|e-commerce|online marketplaces?',

    'automotive': r'automotive|vehicle manufacturers?|automakers?',

    'food_delivery': r'food delivery|grocery delivery|quick commerce',
}


def categories(text):

    return {
        k for k, pattern in INDUSTRIES.items()
        if re.search(
            r'\b(?:' + pattern + r')\b',
            text,
            re.I
        )
    }


def eligibility(post, industry):

    excluded = set()
    required = set()

    # Identify explicitly excluded industries

    for match in re.finditer(
        r'\b(?:not|excluding|except|exclude)\s+([^.!?;]+)',
        post,
        re.I
    ):
        excluded |= categories(match.group(1))

    # Identify required partner industries

    for match in re.finditer(
        r'\b(?:seeking|looking for|inviting|requires?|exclusively for|only for|restricted to)\s+([^.!?;]+)',
        post,
        re.I
    ):

        clause = re.split(
            r'\b(?:to|provide|offer|expand|for|not|excluding|with)\b',
            match.group(1),
            maxsplit=1,
            flags=re.I
        )[0]

        required |= categories(clause)

    actual = categories(industry)

    # Reject explicitly excluded industries

    if actual & excluded:
        return (
            'Recipient industry explicitly '
            'excluded by announcement.'
        )

    # Reject industries that do not meet requirements

    if required and not actual & required:
        return (
            'Recipient industry does not match '
            'the requested partner category: '
            + ', '.join(sorted(required))
            + '.'
        )

    return None


def evaluate(payload):
    reason = eligibility(payload['post'], payload['recipient_industry'])
    if reason:
        return {'score': 0.0, 'reason': reason}
    evidence = opportunity_evidence(payload['post'], payload['recipient_industry'],
                                    payload.get('interests', ''), payload.get('author_industry', ''))
    result = llm(dict(payload, task='relevance', opportunity_evidence=evidence))
    score, reason = result['score'], result['reason']
    if evidence['direct'] and score < .82:
        return {'score': .82, 'reason': 'Opportunity evidence: ' + '; '.join(evidence['direct'])}
    # No blanket rejection for unfamiliar industries or low cosine similarity.
    return {'score': score, 'reason': reason}
