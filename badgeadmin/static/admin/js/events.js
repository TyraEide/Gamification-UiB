'use strict'

function setActivationTime(event) {
    event.preventDefault();
    const now = new Date();
    const defaultInput = now.toLocaleString("nb-NO", {
        year: "numeric",
        month: "2-digit",
        day: "2-digit",
        hour: "2-digit",
        minute: "2-digit"
    });
    const input = prompt("Set activation time?", defaultInput);

    if (input) {
        try {
            const match = input.match(/^(\d{2})\.(\d{2})\.(\d{4}), (\d{2}):(\d{2})$/);
            if (!match) throw new Error("Invalid date.")
            
            const [, d, m, y, h, min] = match
            const activationTime = new Date(`${y}-${m}-${d}T${h}:${min}`);
            const utcString = activationTime.toISOString();
            const baseUrl = event.target.href;
            const url = new URL(baseUrl);
            url.searchParams.set('activation_time', utcString);
            window.location.href = url.toString();
        } catch (err) {
            alert(err);
        }
    }
}