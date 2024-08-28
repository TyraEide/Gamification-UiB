const { SlashCommandBuilder } = require('discord.js');

module.exports = {
    data: new SlashCommandBuilder()
        .setName('mittuib')
        .setDescription('empty'),
    async execute(interaction) {
    }
}