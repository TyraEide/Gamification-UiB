FEATURE_SETTINGS = [
    {
        "name": "discord",
        "description": "Alerts students of receiving badges via Discord. This requires the Discord bot and server environment variables to be set.",
        "toggles_models": {}
    },
    {
        "name": "badges",
        "description": "Lets students see and receive badges on the platform. Teachers can create badges and see what students have earned which badges.",
        "toggles_models": {"Badge", "HasBadge"}
    },
    {
        "name": "tasks",
        "description": "Lets students see what tasks they have completed. Teachers can create and import tasks from Mitt UiB and see what students have completed what tasks. This requires the Mitt UiB environment variables to be set.",
        "toggles_models": {"Task", "DoneTask"}
    },
    {
        "name": "events",
        "description": "Lets students register attendance for events and see what events they have attended. Teachers can create and import tasks from the Mitt UiB course calendar. This requires the Mitt UiB environment variables to be set.",
        "toggles_models": {"Event", "EventType", "HasAttended"}
    },
]