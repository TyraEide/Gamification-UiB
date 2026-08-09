# Developed partly using Microsoft CoPilot
NUMBER_COMPARATOR_CONDITIONS = {
    "exact": {
        "display_name": "equals",
        "type": "number",
        "fields": 1,
    },
    "gte": {
        "display_name": "greater than or equals",
        "type": "number",
        "fields": 1,
    },
    "lte": {
        "display_name": "less than or equals",
        "type": "number",
        "fields": 1,
    },
    "range": {
        "display_name": "between",
        "type": "number",
        "fields": 2,
    },
}

BADGE_REQUIREMENT_FORM_FIELDS = {
    "categories": {
        "task": {
            "display_name": "Task",
            "model": "gamification.donetask",
            "student_field": "student",
            "filters": {
                "score": {
                    "display_name": "Score",
                    "conditions": NUMBER_COMPARATOR_CONDITIONS,
                    "sum": [],
                    "count": [],
                    "order_by": [],
                },
                "num_tasks": {
                    "display_name": "Amount",
                    "conditions": NUMBER_COMPARATOR_CONDITIONS,
                    "sum": [],
                    "count": [
                        {
                            "name": "num_tasks",
                            "field": "id"
                        }
                    ],
                    "order_by": [
                        "student",
                    ],
                }
            },
        },
        "event": {
            "display_name": "Event",
            "model": "gamification.hasattended",
            "student_field": "student",
            "filters": {
                "event__event_type": {
                    "display_name": "Event type",
                    "conditions": {
                        "gamification.eventtype": {
                            "display_name": "is",
                            "type": "object",
                            "fields": 1,
                        },
                    },
                    "sum": [],
                    "count": [],
                    "order_by": [],
                },
                "num_events": {
                    "display_name": "Amount",
                    "conditions": NUMBER_COMPARATOR_CONDITIONS,
                    "sum": [],
                    "count": [
                        {
                            "name": "num_events",
                            "field": "id",
                        }
                    ],
                    "order_by": [
                        "student",
                    ],
                },
            },
        },
    },
}