const { SlashCommandBuilder } = require('discord.js');
const db = require('../../utils/database');
const { execute, fetchFirst, fetchAll } = require('../../sql');

module.exports = {
    data: new SlashCommandBuilder()
        .setName('alert_badges')
        .setDescription('Alerts the student that they have received a badge.')
        .setDMPermission(false)
        .setDefaultMemberPermissions(0),
    async execute(interaction) {
        await interaction.deferReply();
        await interaction.editReply('Alerting students of acheived badges.')
        console.log("moving on.")
        // Get all unalerted badges from database
        try {
            console.log("Fetching unalerted badges...");
            const unalerted_badges = await fetchAll(db, 'SELECT * FROM gamification_hasbadge WHERE alerted = 0');
            console.log(unalerted_badges);
            // Go through badges and alert students + set alerted = true in database
            if (unalerted_badges.length == 0) {
                interaction.followUp(`No badges to alert.`);
            } else {
                console.log("Fetching all members...")
                const members = await interaction.guild.members.fetch();
                console.log(members);
                for (let unalerted_badge of unalerted_badges) {
                    let student_id = unalerted_badge.student_id;
                    let badge_id = unalerted_badge.badge_id;
                    let { student_discordid } = await fetchFirst(db, 'SELECT student_discordid FROM gamification_student WHERE student_sid = ?', [student_id]);
                    let { badge_name } = await fetchFirst(db, 'SELECT badge_name FROM gamification_badge WHERE badge_id = ?', [badge_id]);
                    console.log(`Fetching user ${student_discordid}...`);
                    let user = await members.find(member => member.user.username === `${student_discordid}`);
                    console.log(user);
                    await user.send(`:tada: Congratulations ${student_discordid}, you just received the badge ${badge_name}. Keep up the good work! :partying_face:`);

                    await execute(db, 'UPDATE alerted SET 1 WHERE student = ? AND badge = ?', [student_id, badge_id]);
                }
            }
        } catch (err) {
            console.error(err);
        }
    }
}