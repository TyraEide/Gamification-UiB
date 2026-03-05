# Developed partly using Microsoft CoPilot
NUMBER_COMPARATOR_FILTERS = {
    "exact": {
        "display_name": "equals",
        "values": {
            "x": {
                "type": "number",
            },
        },
    },
    "gte": {
        "display_name": "greater than or equals",
        "values": {
            "x": {
                "type": "number",
            },
        },
    },
    "lte": {
        "display_name": "less than or equals",
        "values": {
            "x": {
                "type": "number",
            },
        },
    },
    "between": {
        "display_name": "between",
        "values": {
            "x": {
                "type": "number",
            },
            "y": {
                "type": "number",
            }
        },
    },
}

BADGE_REQUIREMENT_FORM_FIELDS = {
    "categories": {
        "task": {
            "display_name": "Task",
            "model": "gamification.donetask",
            "filters": {
                "score": {
                    "display_name": "Score",
                    "conditions": NUMBER_COMPARATOR_FILTERS,
                    "sum": [],
                    "count": [],
                    "order_by": [],
                },
                "num_tasks": {
                    "display_name": "Amount",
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
            },
        },
        "event": {
            "display_name": "Event",
            "model": "gamification.hasattended",
            "filters": {
                "event__event_type": {
                    "display_name": "Event type",
                    "conditions": [
                        {
                            "display_name": "is",
                            "values": {
                                "x": {
                                    "type": "select",
                                    "model": "gamification.eventtype",
                                },
                            },
                        },
                    ],
                    "sum": [],
                    "count": [],
                    "order_by": [],
                },
                "num_events": {
                    "display_name": "Amount",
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
            },
        },
    },
}