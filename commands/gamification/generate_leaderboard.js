const { SlashCommandBuilder } = require('discord.js');
const db = require('../../utils/database');
const { fetchAll } = require('../../utils/sql');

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
        try {
            await interaction.deferReply();
            const number = interaction.options.getInteger('number') ?? 3;

            const students = await fetchAll(db, 'SELECT student_discord_id, student_total_points FROM gamification_student ORDER BY student_total_points DESC limit ?', [number]);
            let leaderboard = `**:trophy: Top ${number} Leaderboard :trophy:\n**`;
            let student_discord_ids = []
            for (const student of students) {
                student_discord_ids.push(student.student_discord_id);
            }
            console.log(student_discord_ids);
            let student_discord_users = await interaction.guild.members.fetch({user: student_discord_ids});
            console.log(student_discord_users);

            
            for (let i = 0; i < students.length; i++) {
                let discord_id = student_discord_users[i];
                let total_points = students[i].student_total_points;
                let emoji = ':medal:';
                if (i == 0) {
                    emoji = ':first_place:';
                } else if (i == 1) {
                    emoji = ':second_place:';
                } else if (i == 2) {
                    emoji = ':third_place:';
                }
                leaderboard += `\n${i+1}. ${emoji} **<@${discord_id}>** - ${total_points}`;
            }

            await interaction.editReply(leaderboard);
        } catch (err) {
            interaction.editReply("An error occured when trying to generate the leaderboard.");
            console.error(err);
        }
    }
}