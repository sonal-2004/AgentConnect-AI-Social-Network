
"""Bounded feedback adjustment, specific to recipient and sender industry."""


def adjustment(c, agent, industry):

    rows = c.execute('''
        SELECT f.relevant, r.status
        FROM routes r
        JOIN posts p ON p.id = r.post
        JOIN agents a ON a.id = p.author
        LEFT JOIN feedback f
            ON f.post = r.post AND f.agent = r.agent
        WHERE r.agent = ?
        AND a.industry = ? COLLATE NOCASE
        AND r.status IN (
            'engaged',
            'ignored',
            'notified_error'
        )
        ORDER BY r.post DESC
        LIMIT 30
    ''', (agent, industry)).fetchall()

    # Explicit feedback overrides implicit engagement.
    signals = [
        1 if r[0] else -1
        for r in rows
        if r[0] is not None
    ]

    implicit = [
        0.25
        for r in rows
        if r[0] is None and r[1] == 'engaged'
    ]

    return (
        0.10 * sum(signals + implicit)
        / (5 + len(signals) + len(implicit))
    )


def adjusted_score(score, delta):

    # Never restore excluded or weak matches.
    if score < 0.65:
        return score

    return max(0.0, min(1.0, score + delta))
