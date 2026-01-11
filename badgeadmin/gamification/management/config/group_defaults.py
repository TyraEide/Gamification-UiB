GROUP_DEFAULT_PERMISSIONS = {
    "Student": {
        "badge": {"view"},
        "event": {"view"},
        "task": {"view"},
    },
    "Teacher": {
        "badge": {"ALL"},
        "event": {"ALL"},
        "eventtype": {"ALL"},
        "task": {"ALL"},
        "setting": {"view", "change"},
        "student": {"ALL"},
        "studentid": {"ALL"},
        "staffrole": {"view"},
        "staffid": {"ALL"},
        "hasattended": {"ALL"},
        "hasbadge": {"view"},
        "donetask": {"ALL"},
    },
    "Ta": {
        "badge": {"view"},
        "event": {"ALL"},
        "eventtype": {"ALL"},
        "task": {"view"},
        "student": {"ALL"},
        "studentid": {"view", "add", "change", "delete"},
        "staffrole": {"view"},
        "staffid": {"view"},
        "hasattended": {"ALL"},
        "hasbadge": {"view"},
        "donetask": {"view"},
    }
}

STAFF_ROLES = {
    "Teacher",
    "Ta",
}