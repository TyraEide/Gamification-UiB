const { SlashCommandBuilder } = require('discord.js');
const db = require('../../utils/database');
const client = require('../../index');
console.log(client);

module.exports = {
    data: new SlashCommandBuilder()
        .setName('alert_badges')
        .setDescription('Alerts the student that they have received a badge.')
        .setDMPermission(false)
        .setDefaultMemberPermissions(0),
    async execute(interaction) {
        await interaction.deferReply();
        db.all('SELECT * FROM gamification_hasbadge WHERE alerted = 0', [], (err, rows) => {
            console.log(rows);
            if (err) {
                console.error(err.message);
            } 
            if (rows.length == 0) {
                interaction.editReply(`No badges to alert.`);
            } else {
                for (let row of rows) {
                    console.log(row);
                    let student_id = row.student_id;
                    let badge_id = row.badge_id;
                    db.get('SELECT student_discordid FROM gamification_students WHERE student_sid = ?', [student_id], (err, row) => {
                        if (err) {
                            console.error(err.message);
                        }
                        if (row) {
                            user = client.users.fetch(`${row.student_discordid}`);
                            user.send("Hello!");
                        }
                    });
                }
                interaction.editReply(`Found something!`);
            }
        });
    }
}