'use strict'

function setActivationTime(event) {
    event.preventDefault();
    const now = new Date();
    const defaultInput = now.toISOString().slice(0, 16).replace("T", " "); 
    var input = prompt("Set activation time?", defaultInput);

    if (input) {
        try {
            const activation_time = new Date(input);
            const utcString = activation_time.toISOString(); 
            const baseUrl = event.target.href;
            const url = new URL(baseUrl);
            url.searchParams.set('activation_time', utcString);
            window.location.href = url.toString();
        } catch (err) {
            alert("Invalid date.")
        }
    }
}