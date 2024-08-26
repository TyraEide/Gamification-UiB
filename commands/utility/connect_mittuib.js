const { SlashCommandBuilder } = require('discord.js');

module.exports = {
    data: new SlashCommandBuilder()
        .setName('mittuib')
        .setDescription(''),
    async execute(interaction) {
        await interaction.deferReply();
        
    }
}