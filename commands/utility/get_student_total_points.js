const { SlashCommandBuilder } = require('discord.js');
const db = require('../../utils/database');

module.exports = {
    data: new SlashCommandBuilder()
        .setName('get_student_total_points')
        .setDescription('Gets the total amount of points for a given student.')
        ,
    async execute(interaction) {
        interaction.deferReply();
        student_id = interaction.options.getString('student');
        await db.query('SELECT student_total_points FROM badges_student WHERE student_discordid = ?', [student_id], (err, row) => {
            if (err) {
                console.error(err.message);
            }
            if (row) {
                interaction.reply('{student_id} total points: {response}');
            } else {
                interaction.reply('No student with the id {student_id} found.');
            }
        });
    }
}