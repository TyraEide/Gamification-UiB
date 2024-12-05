const { SlashCommandBuilder } = require('discord.js');
const db = require('../../utils/database');
const { execute, fetchFirst, fetchAll } = require('../../utils/sql');

module.exports = {
    data: new SlashCommandBuilder()
        .setName('alert_badges')
        .setDescription('Alerts the student that they have received a badge.')
        .setDMPermission(false)
        .setDefaultMemberPermissions(0),
    async execute(interaction) {
        await interaction.deferReply();
        await interaction.editReply('Alerting students of acheived badges.')
        // Get all unalerted badges from database
        try {
            const unalerted_badges = await fetchAll(db, 'SELECT * FROM gamification_hasbadge WHERE alerted = 0');
            console.log(unalerted_badges);
            // Go through badges and alert students + set alerted = true in database
            if (unalerted_badges.length == 0) {
                interaction.followUp(`No badges to alert.`);
            } else {
                const query = `
                    SELECT gs.student_discord_id
                    FROM gamification_student gs
                    JOIN gamification_studentid gsid ON gs.student_id_id = gsid.sid
                    WHERE gsid.sid = ?
                `
                for (let unalerted_badge of unalerted_badges) {
                    let student_id = unalerted_badge.student_id;
                    let badge_id = unalerted_badge.badge_id;
                    let { student_discord_id } = await fetchFirst(db, query, [student_id]);
                    let { badge_name } = await fetchFirst(db, 'SELECT badge_name FROM gamification_badge WHERE id = ?', [badge_id]);
                    let user = await interaction.guild.members.fetch(student_discord_id).get("user");
                    await user.send(`Congratulations ${user.gobalName}, you just received the badge ${badge_name}. Keep up the good work! :partying_face:`);
                    
                    await execute(db, 'UPDATE gamification_hasbadge SET alerted = 1 WHERE student_id = ? AND badge_id = ?', [student_id, badge_id]);
                }
            }
        } catch (err) {
            interaction.editReply("An error occured when trying to alert the badges.")
            console.error(err);
        }
    }
}