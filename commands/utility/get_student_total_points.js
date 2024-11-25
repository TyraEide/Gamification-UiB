const { SlashCommandBuilder } = require('discord.js');
const db = require('../../utils/database');
const { fetchFirst } = require('../../utils/sql');

module.exports = {
    data: new SlashCommandBuilder()
        .setName('get_student_total_points')
        .setDescription('Gets the total amount of points for a given student.')
        .addStringOption(options =>
            options.setName('student')
                .setDescription('Discord id of the student to get the total points for.')
        ),
    async execute(interaction) {
        try {
            await interaction.deferReply();
            const student_id = interaction.options.getString('student');
            const student = await fetchFirst(db, 'SELECT student_total_points FROM gamification_student WHERE student_id_id = ?', [student_id]);
            if (student) {
                interaction.editReply(`${row.student_total_points}`)
            }
            db.get('SELECT student_total_points FROM gamification_student WHERE student_id_id = ?', [student_id], (err, row) => {
                if (err) {
                    console.error(err.message);
                }
                if (row) {
                    interaction.editReply(`${row.student_total_points}`)
                } else {
                    interaction.editReply(`No student with the id ${student_id} found.`);
                }
            });
        } catch (err) {
            console.error(err);
        }
    }
}