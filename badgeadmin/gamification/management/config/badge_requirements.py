# Developed partly using Microsoft CoPilot
NUMBER_COMPARATOR_FILTERS = [
    {
        "display_name": "equals",
        "values": [
            {
                "type": "number",
                "condition": "exact",
            },
        ],
    },
    {
        "display_name": "greater than or equals",
        "values": [
            {
                "type": "number",
                "condition": "gte",
            },
        ],
    },
    {
        "display_name": "less than or equals",
        "values": [
            {
                "type": "number",
                "condition": "lte",
            },
        ],
    },
    {
        "display_name": "between",
        "values": [
            {
                "type": "number",
                "condition": "range",
            },
        ],
    },
]

BADGE_REQUIREMENT_FORM_FIELDS = {
    "categories": [
        {
            "display_name": "Task",
            "model": "gamification.donetask",
            "filters": [
                {
                    "display_name": "Score",
                    "field": "score",
                    "conditions": NUMBER_COMPARATOR_FILTERS,
                    "sum": [],
                    "count": [],
                    "order_by": [],
                },
                {
                    "display_name": "Amount",
                    "field": "num_tasks",
                    "conditions": NUMBER_COMPARATOR_FILTERS,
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
            ]
        },
        {
            "display_name": "Event",
            "model": "gamification.hasattended",
            "filters": [
                {
                    "display_name": "Event type",
                    "field": "event__event_type",
                    "conditions": [
                        {
                            "display_name": "is",
                            "values": [
                                {
                                    "type": "select",
                                    "model": "gamification.eventtype",
                                },
                            ],
                        },
                    ],
                    "sum": [],
                    "count": [],
                    "order_by": [],
                },
                {
                    "display_name": "Amount",
                    "field": "num_events",
                    "conditions": NUMBER_COMPARATOR_FILTERS,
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
            ],
        },
    ],
}