const { SlashCommandBuilder } = require('discord.js');

module.exports = {
    data: new SlashCommandBuilder()
        .setName('example_badge')
        .setDescription('Sends a message about acheiving an example badge.'),
    async execute(interaction) {
        await interaction.reply('Congratulations! You received the badge [NAME] for [REQUIREMENT]. You have gained [POINTS]!');
    }
}