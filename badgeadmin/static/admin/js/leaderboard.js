'use strict'

function confirmSharing(event) {
    event.preventDefault();
    var confirmed = confirm("Are you sure you want to share the top 5 leaderboard to Discord?");
    if (confirmed) {
        window.location.href = event.target.href;
    }
}