def analyze_weak_topics(questions):

    topic_stats = {}

    for q in questions:

        topic = q["topic"]

        if topic not in topic_stats:
            topic_stats[topic] = {
                "correct": 0,
                "wrong": 0
            }

        if q["is_correct"]:
            topic_stats[topic]["correct"] += 1
        else:
            topic_stats[topic]["wrong"] += 1

    weak_topics = sorted(
        topic_stats.items(),
        key=lambda x: x[1]["wrong"],
        reverse=True
    )

    return weak_topics