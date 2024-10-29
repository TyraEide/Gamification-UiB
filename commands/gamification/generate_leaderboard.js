const { SlashCommandBuilder } = require('discord.js');
const db = require('../../utils/database');
const { execute, fetchFirst, fetchAll } = require('../../sql');

module.exports = {
    data: new SlashCommandBuilder()
        .setName('generate_leaderboard')
        .setDescription('Generate a leaderboard of the top X students. Default is 3.')
        .setDMPermission(false)
        .setDefaultMemberPermissions(0)
        .addIntegerOption(option =>
            option.setName('number')
                .setDescription('The number of students to include in the leaderboard. Minimum is 3, maximum 10.')
                .setMaxValue(10)
                .setMinValue(3)
        ),
    async execute(interaction) {
        await interaction.deferReply();
        const number = interaction.options.getInteger('number') ?? 3;

        const students = await fetchAll(db, 'SELECT student_discordid, student_total_points FROM gamification_student ORDER BY student_total_points DESC limit ?', [number]);
        let leaderboard = `**:trophy: Top ${number} Leaderboard :trophy:\n**`
        let student_ids = []
        const members = await interaction.guild.members.fetch();
        for (let student of students) {
            let user = await members.find(member => member.user.username === `${student.student_discordid}`);
            student_ids.push(user ? user.id : null);
        }

        for (let i = 0; i < students.length; i++) {
            let student = students[i];
            let emoji = ':medal:';
            if (i == 0) {
                emoji = ':first_place:';
            } else if (i == 1) {
                emoji = ':second_place:';
            } else if (i == 2) {
                emoji = ':third_place:';
            }
            leaderboard += `\n${i+1}. ${emoji} **<@${student_ids[i]}>** - ${student.student_total_points}`;
        }

        await interaction.editReply(leaderboard);
    }
}