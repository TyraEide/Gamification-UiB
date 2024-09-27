const { SlashCommandBuilder } = require('discord.js');
const db = require('../../utils/database');

module.exports = {
    data: new SlashCommandBuilder()
        .setName('get_student_total_points')
        .setDescription('Gets the total amount of points for a given student.')
        .addStringOption(options =>
            options.setName('student')
                .setDescription('Discord id of the student to get the total points for.')
        ),
    async execute(interaction) {
        await interaction.deferReply();
        const student_id = interaction.options.getString('student');
        db.get('SELECT student_total_points FROM badges_student WHERE student_discordid = ?', [student_id], (err, row) => {
            if (err) {
                console.error(err.message);
            }
            if (row) {
                interaction.editReply(`Found something!`)
                console.log(`${row.student_total_points} total points:`);
            } else {
                interaction.editReply(`No student with the id found.`);
            }
        });
    }
}