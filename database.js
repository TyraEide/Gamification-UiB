// Fil generert av Microsoft Copilot
const sqlite3 = require('sqlite3').verbose();

// Åpne en databaseforbindelse
const db = new sqlite3.Database('./badgeadmin/db.sqlite3', (err) => {
  if (err) {
    console.error('Error connecting to the database:', err.message);
    return;
  }
  console.log('Connected to the SQLite database.');
});

module.exports = db;
