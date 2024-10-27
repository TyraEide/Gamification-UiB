const { SlashCommandBuilder } = require('discord.js');
const db = require('../../utils/database');

module.exports = {
    data: new SlashCommandBuilder()
        .setName('alert_badges')
        .setDescription('Alerts the student that they have received a badge.'),
    async execute(interaction) {
        await interaction.deferReply();
        const unalerted_hasbadges = {};
        db.all('SELECT * FROM gamification_hasbadge WHERE alerted = False', [], (err, rows) => {
            if (err) {
                console.error(err.message);
            }
            if (rows) {
                for (let row in rows) {
                    unalerted_hasbadges += row;
                }
                if (_.isEmpty(unalerted_hasbadges)) {
                    interaction.editReply(`No badges to alert.`);
                }
                interaction.editReply(unalerted_hasbadges);
            } else {
                interaction.editReply(`No badges to alert.`);
            }
        });
    }
}