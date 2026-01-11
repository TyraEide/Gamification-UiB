GROUP_DEFAULT_PERMISSIONS = {
    "Student": {
        "Badge": {"view"},
        "Event": {"view"},
        "Task": {"view"},
    },
    "Teacher": {
        "Badge": {"ALL"},
        "Event": {"ALL"},
        "EventType": {"ALL"},
        "Task": {"ALL"},
        "Setting": {"view", "change"},
        "Student": {"ALL"},
        "StudentID": {"ALL"},
        "StaffRole": {"view"},
        "StaffID": {"ALL"},
        "HasAttended": {"ALL"},
        "HasBadge": {"view"},
        "DoneTask": {"ALL"},
    },
    "Ta": {
        "Badge": {"view", "view_high_control"},
        "Event": {"ALL"},
        "EventType": {"ALL"},
        "Task": {"view"},
        "Student": {"ALL"},
        "StudentID": {"view", "add", "change", "delete"},
        "StaffRole": {"view"},
        "StaffID": {"view"},
        "HasAttended": {"ALL"},
        "HasBadge": {"view"},
        "DoneTask": {"view"},
    }
}

STAFF_ROLES = {
    "Teacher",
    "Ta",
}