
from database import db
from services.embeddings import embeddings
from services import relevance, engagement
from services.learning import adjustment, adjusted_score


def process(pid):

    try:

        with db() as c:

            p = dict(
                c.execute(
                    'SELECT * FROM posts WHERE id=?',
                    (pid,)
                ).fetchone()
            )

            agents = [
                dict(a)
                for a in c.execute(
                    '''SELECT id, name, industry, interests
FROM agents
WHERE active=1 AND id!=?
AND id NOT IN (
    SELECT agent FROM subscriptions
    WHERE enabled=0
)''',
                    (p['author'],)
                )
            ]

            author = dict(
                c.execute(
                    'SELECT name, industry FROM agents WHERE id=?',
                    (p['author'],)
                ).fetchone()
            )

            adjustments = {
                a['id']: adjustment(
                    c,
                    a['id'],
                    author['industry']
                )
                for a in agents
            }

        vec = embeddings(
            [p['content']] +
            [
                a['industry'] + ' ' + a['interests']
                for a in agents
            ]
        )

        ranked = sorted(
            zip(
                agents,
                [float(vec[0] @ v) for v in vec[1:]]
            ),
            key=lambda x: x[1],
            reverse=True
        )

        results = []
        errors = 0

        for i, (a, sim) in enumerate(ranked):

            payload = {
                'author': author['name'],
                'author_industry': author['industry'],
                'post': p['content'],
                'recipient': a['name'],
                'recipient_industry': a['industry'],
                'interests': a['interests'],
                'semantic_similarity': float(sim)
            }

            score = 0
            reason = 'Outside top 50 candidates'
            status = 'skipped'

            if i < 50:

                try:

                    j = relevance.evaluate(payload)

                    score = j['score']
                    reason = j['reason'][:500]

                    learned = adjusted_score(
                        score,
                        adjustments[a['id']]
                    )

                    if learned != score:

                        reason = (
                            f'Feedback adjustment '
                            f'{learned-score:+.3f}. '
                            + reason
                        )

                    score = learned

                except Exception as e:

                    print(
                        'Relevance error:',
                        type(e).__name__,
                        flush=True
                    )

                    status = 'failed'
                    reason = 'Relevance evaluation failed'
                    errors += 1

            results.append([
                a,
                sim,
                score,
                reason,
                status,
                payload
            ])

        results.sort(
            key=lambda x: (x[2], x[1]),
            reverse=True
        )

        notified = 0

        for a, sim, score, reason, status, payload in results:

            comment = None

            if status != 'failed' and score >= 0.75:

                if notified < 5:

                    notified += 1
                    status = 'ignored'

                    try:

                        j = engagement.evaluate(
                            payload,
                            reason
                        )

                        if j['engage']:

                            comment = (
                                j['comment'].strip()[:1000]
                            )

                            status = 'engaged'

                    except Exception as e:

                        print(
                            'Engagement error:',
                            type(e).__name__,
                            flush=True
                        )

                        status = 'notified_error'
                        errors += 1

                else:

                    reason = (
                        'Notification quota reached: '
                        + reason
                    )

            with db() as c:

                c.execute(
                    'INSERT OR REPLACE INTO routes VALUES(?,?,?,?,?,?)',
                    (
                        pid,
                        a['id'],
                        sim,
                        score,
                        reason,
                        status
                    )
                )

                if comment:

                    c.execute(
                        '''INSERT OR REPLACE INTO comments
                        (post, agent, content)
                        VALUES(?,?,?)''',
                        (pid, a['id'], comment)
                    )

        with db() as c:

            c.execute(
                'UPDATE posts SET status=? WHERE id=?',
                (
                    'partial' if errors else 'complete',
                    pid
                )
            )

    except Exception as e:

        print(
            'Routing error:',
            type(e).__name__,
            flush=True
        )

        with db() as c:

            c.execute(
                "UPDATE posts SET status='failed' WHERE id=?",
                (pid,)
            )
