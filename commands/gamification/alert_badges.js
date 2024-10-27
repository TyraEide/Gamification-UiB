const { SlashCommandBuilder } = require('discord.js');
const db = require('../../utils/database');

module.exports = {
    data: new SlashCommandBuilder()
        .setName('alert_badges')
        .setDescription('Alerts the student that they have received a badge.'),
    async execute(interaction) {
        await interaction.deferReply();
        const unalerted_hasbadges = {};
        db.all('SELECT * FROM gamification_hasbadge WHERE alerted = 0', [], (err, rows) => {
            console.log(rows);
            if (err) {
                console.error(err.message);
            } 
            if (rows.length == 0) {
                interaction.editReply(`No badges to alert.`);
            } else {
                for (let row in rows) {
                    console.log(row)
                    unalerted_hasbadges += row;
                }
                interaction.editReply(unalerted_hasbadges);
            }
        });
    }
}