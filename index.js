const fs = require('node:fs');
const path = require('node:path');
const { Client, Events, GatewayIntentBits, ActionRowBuilder, ButtonBuilder } = require('discord.js');
const { token } = require('./config.json');
const db = require('./utils/database');
const { execute, fetchFirst, fetchAll } = require('./utils/sql');
const moment = require('moment');
const { validateSurvey, registerAnswer, goBack, replyToInteraction } = require('./survey');

const client = new Client({
    intents: [
        GatewayIntentBits.Guilds,
        GatewayIntentBits.GuildMessages,
        GatewayIntentBits.MessageContent,
		GatewayIntentBits.GuildMembers,
        GatewayIntentBits.DirectMessageReactions,
    ]
});

//---------------------------------------------- Points for messages -------------------------------------------------------------------------------
client.on(Events.MessageCreate, async message => {
	if(!message?.author.bot) {
        try {
            const { student, user_id, last_message_time } = await fetchFirst(db, 'SELECT id AS student, user_id, last_message_time FROM gamification_student WHERE student_discord_id = ?', [message.author.id]);
            if (student) {
                const messageTime = moment(message.createdAt.toISOString());
                let point = false;

                // Only give points once every half minute
                let cooldown_finished = true;
                if (last_message_time) {
                    const diff = messageTime.diff(last_message_time, 'seconds');
                    if(diff < 30) {
                        cooldown_finished = false;
                    }
                }

                // Only give points if student is in experiment group and last message time
                let experiment_group = false;
                const result = await fetchAll(db, 'SELECT ag.name AS user_group FROM auth_user_groups aug JOIN auth_group ag ON aug.group_id = ag.id WHERE aug.user_id = ?;', [user_id]);
                const user_groups = result.map(row => row.user_group);
                if (user_groups.includes("Experiment_High") || user_groups.includes("Experiment_Low")) {
                    experiment_group = true;
                }
                
                // Only give points for messages over 50 characters
                if (message.content.length >= 50 && cooldown_finished && experiment_group) {
                    point = true;
                    updatePoints = 'UPDATE gamification_student SET student_total_points = student_total_points + 1, last_message_time = ? WHERE student_discord_id = ?';
                    await execute(db, updatePoints, [messageTime.toISOString(), message.author.id]);

                }

                // Register message event
                await execute(db, 'INSERT INTO monitoring_discordmessage (student_id, timestamp, character_count, gave_point) VALUES (?, ?, ?, ?)', [student, messageTime.toISOString(), message.content.length, point]);

            }
        } catch (error) {
            console.log(error);
        }
	}
} );

//---------------------------------------------- Survey -------------------------------------------------------------------------------
client.on('interactionCreate', async interaction => {
    try {
        await interaction.deferUpdate();

        if (interaction.customId.includes('start_survey')) {
            await validateSurvey(interaction);
        } else if (interaction.customId.includes('answer')) {
            await registerAnswer(interaction);
        } else if (interaction.customId.includes('back')) {
            await goBack(interaction);
        }

    } catch (error) {
        let surveyNumber;
        if (interaction.customId.includes("back")) {
            surveyNumber = interaction.customId.split("_")[1];
        } else {
            surveyNumber = interaction.customId.split("_")[2]; 
        }
        console.log("An error occured:", error)
        restartButton = new ActionRowBuilder()
                    .addComponents(
                        new ButtonBuilder()
                            .setCustomId(`start_survey_${surveyNumber}`)
                            .setLabel('Start survey')
                            .setStyle(ButtonStyle.Primary)
                        );
        await replyToInteraction(interaction, "An unknown error occured while filling out the survey. Please try again and contact the bot administrator if the error persists.", [restartButton])
    }
});

//---------------------------------------------- Initialize commands -------------------------------------------------------------------------------
// client.commands = new Collection();

// // Line 18-34 source: https://discordjs.guide/creating-your-bot/command-handling.html#loading-command-files
// const foldersPath = path.join(__dirname, 'commands');
// const commandFolders = fs.readdirSync(foldersPath);

// for (const folder of commandFolders) {
//     const commandsPath = path.join(foldersPath, folder);
//     const commandFiles = fs.readdirSync(commandsPath).filter(file => file.endsWith('.js'));
//     for (const file of commandFiles) {
// 		const filePath = path.join(commandsPath, file);
// 		const command = require(filePath);
// 		// Set a new item in the Collection with the key as the command name and the value as the exported module
// 		if ('data' in command && 'execute' in command) {
// 			client.commands.set(command.data.name, command);
// 		} else {
// 			console.log(`[WARNING] The command at ${filePath} is missing a required 'data' or 'execute' property.`);
// 		}
// 	}
// }

// // Lines 37-57 source: https://discordjs.guide/creating-your-bot/command-handling.html#executing-commands
// client.on(Events.InteractionCreate, async interaction => {
//     if (!interaction.isChatInputCommand()) return;
    
//     const command = interaction.client.commands.get(interaction.commandName);

// 	if (!command) {
// 		console.error(`No command matching ${interaction.commandName} was found.`);
// 		return;
// 	}

// 	try {
// 		await command.execute(interaction);
// 	} catch (error) {
// 		console.error(error);
// 		if (interaction.replied || interaction.deferred) {
// 			await interaction.followUp({ content: 'There was an error while executing this command!', ephemeral: true });
// 		} else {
// 			await interaction.reply({ content: 'There was an error while executing this command!', ephemeral: true });
// 		}
// 	}
// });

client.login(token);