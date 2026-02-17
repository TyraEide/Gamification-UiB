BADGE_REQUIREMENT_FORM_FIELDS = {
    "task": {
        "table": "gamification_donetask",
        "alias": "dt",
        "select_field": "dt.student_id",
        "conditions": {
            "points": {
                "label": "Points",
                "field": "dt.score",
                "subconditions": {
                    "min": {
                        "label": "Minimum",
                        "fields": [{"name": "x", "type": "number"}],
                        "output": {
                            "type": "filter",
                            "op": ">=",
                            "value_field": "x",
                        }
                    },
                    "between": {
                        "label": "Between",
                        "fields": [
                            {"name": "x", "type": "number"},
                            {"name": "y", "type": "number"},
                        ],
                        "output": {
                            "type": "filter",
                            "op": "BETWEEN",
                            "value_fields": ["x", "y"],
                        }
                    },
                    "equals": {
                        "label": "Equals",
                        "fields": [{"name": "x", "type": "number"}],
                        "output": {
                            "type": "filter",
                            "op": "=",
                            "value_field": "x"
                        }
                    }
                }
            },
            # "task_id": {
            #     "label": "Do specific task",
            #     "subconditions": {
            #         "equals_id": {
            #             "fields": [{"name": "id", "type": "number"}],
            #             "sql": lambda f: f"task_id = {f['id']}"
            #         }
            #     }
            # },
            # "amount": {
            #     "label": "Do a certain amount of tasks",
            #     "subconditions": {
            #         "fields": [{"name": "x", "type": "number"}],
            #         "sql": lambda f: f"GROUP BY dt.student_id HVAING COUNT(task_id) = {f['x']}"
            #     }
            # }
        }
    }
}