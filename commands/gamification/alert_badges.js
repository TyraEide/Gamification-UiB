const { SlashCommandBuilder } = require('discord.js');
const db = require('../../utils/database');
const client = require('../../index');

module.exports = {
    data: new SlashCommandBuilder()
        .setName('alert_badges')
        .setDescription('Alerts the student that they have received a badge.')
        .setDMPermission(false)
        .setDefaultMemberPermissions(0),
    async execute(interaction) {}
}