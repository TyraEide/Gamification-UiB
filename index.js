const fs = require('node:fs');
const path = require('node:path');
const { Client, Collection, Events, GatewayIntentBits, ButtonBuilder, ActionRowBuilder, ButtonStyle } = require('discord.js');
const { token } = require('./config.json');
const { Console } = require('node:console');
const db = require('./utils/database');
const { execute, fetchFirst, fetchAll } = require('./utils/sql');
const moment = require('moment');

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
        // Only give points for messages over 50 characters
        if (message.content.length >= 50) {
            // Only give points once every half minute
            let res = await fetchFirst(db, 'SELECT last_message_time FROM gamification_student WHERE student_discord_id = ?', [message.author.id]);
            if (res) {
                let lastMessageTime = res['last_message_time'];
                
                if (lastMessageTime) {
                    let now = moment.utc();
                    let diff = now.diff(lastMessageTime, 'seconds');
                    if(diff < 30) {
                        return
                    }
                }

                // Update points and last message point time
                try {            
                    updatePoints = 'UPDATE gamification_student SET student_total_points = student_total_points + 1, last_message_time = CURRENT_TIMESTAMP WHERE student_discord_id = ?';
                    await execute(db, updatePoints, [message.author.id]);
                } catch (error) {
                    console.log(error);
                }
            }
        }
	}

} );

//---------------------------------------------- Survey -------------------------------------------------------------------------------
const surveySession = new Map();

client.on('interactionCreate', async interaction => {
    if (interaction.customId === 'start_survey') {
        try {
            await interaction.deferUpdate();
            await initializeUserSession(interaction.user.id);
            await sendNewQuestion(interaction);

        } catch  (error) {
            replyErrorMessage(interaction, error);
        }
    }

    if (interaction.customId.includes('answer')) {
        try {
            await interaction.deferUpdate();
            await temporarilyStoreAnswers(interaction);
            await updateSurveyProgress(1, interaction.user);
            await sendNewQuestion(interaction);
        } catch (error) {
            replyErrorMessage(interaction, error);
        }
    }

    if (interaction.customId === 'back') {
        try { 
            await interaction.deferUpdate()
            await updateSurveyProgress(-1, interaction.user)
            await sendNewQuestion(interaction);
        } catch (error) {
            replyErrorMessage(interaction, error);
        }
    }
}
);

async function replyErrorMessage(interaction, error) {
    console.log('Error starting the survey:', error);
    if (interaction.deferred || interaction.replied) {
        await interaction.editReply({
            content: 'An error occurred during the survey. Please try again later.',
            components: []
        });
    } else {
        await interaction.reply({
            content: 'An error occurred during starting the survey. Please try again later.',
            components: []
        });
    }
}

async function initializeUserSession(userId) {
    return getAllQuestions()
        .then(q => shuffleArray(q))
        .then(q => surveySession.set(userId, {
            questionList: q,
            currentIndex: 0,
            answers: new Map()
        }));
}

async function getAllQuestions() {
    return fetchAll(db, 'SELECT * FROM questionnaire_question WHERE excluded = ?', [false])
        .then(questions => {
            return questions.map(q => ({
                id: q['id'],
                question: q['question_description'], 
                answerTypeId: q['answer_type_id']}))});
}

// Souce: https://bost.ocks.org/mike/shuffle/
async function shuffleArray(array) {
    let m = array.length;
    while (m) {
        let i = Math.floor(Math.random() * m--);
        [array[m], array[i]] = [array[i], array[m]]
    }
    return array
}

async function temporarilyStoreAnswers(interaction) {
    const answer = interaction.customId.split("_")[1]

    const userSession = surveySession.get(interaction.user.id);
    const currentIndex = userSession['currentIndex'];
    const answers = userSession['answers'];
    const currentQuestionId = userSession['questionList'][currentIndex]['id'];

    answers.set(currentQuestionId, answer);
}

async function writeAnswersToDatabase(interaction) {
    const userSession = surveySession.get(interaction.user.id);
    const answers = userSession['answers'];

    const {studentId} = await fetchFirst(db, 'SELECT id FROM gamification_student WHERE student_discord_id = ?', [interaction.user.id]);
    console.log(studentId);
    const registrationTime = moment.utc().toString();

    await answers.forEach(async (key, value) => {
        await execute(db, 'INSERT INTO questionnaire_answer (question_id, answer, student_id, timestamp) VALUES (?, ?, ?, ?)', [key, value, studentId, registrationTime]);
    });
}

async function updateSurveyProgress(delta, user) {
    const userSession = surveySession.get(user.id);
    const currentIndex = userSession['currentIndex'];
    const totalQuestions = userSession['questionList'].length

    if (currentIndex + delta < 0 || currentIndex + delta > totalQuestions) {
        throw new Error(`Index ${currentIndex + delta} not in range for survey question list.`)
    }
    userSession['currentIndex'] += delta;
}

async function sendNewQuestion(interaction) {
    const userSession = surveySession.get(interaction.user.id);
    const totalQuestions = userSession['questionList'].length;
    const currentIndex = userSession['currentIndex'];

    if (currentIndex >= totalQuestions) {
        await writeAnswersToDatabase(interaction);
        interaction.user.send({
            content: 'Thank you for responding to this survey! Your input is greatly appreciated.'
        });
        
    } else {
        const currentQuestion = userSession['questionList'][currentIndex];
        const question = currentQuestion['question'];
        const answerTypeId = currentQuestion['answerTypeId'];
        
        const components = await buildReactionRow(answerTypeId);
        components.push(await buildNavigationRow(currentIndex));

        interaction.user.send({
            content: `Question ${currentIndex + 1} of ${totalQuestions}: ${question}`,
            components: components
        });
    }
    await deleteMessage(interaction.user, interaction.message.id);
}

async function deleteMessage(user, messageId) {
    const channel = await user.createDM();
    await channel.messages.delete(messageId);
}

async function buildReactionRow(answerTypeId) {
    const reactions = await getReactionsForAnswerType(answerTypeId);
    const rows = [];
    let currentRow = new ActionRowBuilder();

    reactions.forEach((reaction, index) => {
        let reactionButton = new ButtonBuilder()
            .setCustomId(`answer_${reaction}`)
            .setLabel(reaction)
            .setStyle(ButtonStyle.Primary);
        
        currentRow.addComponents(reactionButton);

        // Can only have 5 buttons in one row
        if ((index + 1) % 5 === 0 || index === reactions.length - 1) {
            // Can only have 5 rows in one message
            if (rows.length === 5) {
                throw new Error('Cannot have more than 5 rows in one message.');
            } else if (currentRow.components.length > 0) {
                rows.push(currentRow);
                currentRow = new ActionRowBuilder();
            }
        }
    });

    return rows;
}

async function buildNavigationRow(currentIndex) {
    return new ActionRowBuilder()
            .addComponents(
                new ButtonBuilder()
                    .setCustomId('back')
                    .setLabel('Go back')
                    .setStyle(ButtonStyle.Secondary)
                    .setDisabled(currentIndex === 0),
                new ButtonBuilder()
                    .setCustomId('start_survey')
                    .setLabel('Restart')
                    .setStyle(ButtonStyle.Danger)
            );
}

async function getReactionsForAnswerType(answerTypeId) {
    const typeName = await fetchFirst(db, `SELECT type_name FROM questionnaire_answertype WHERE id = ?`, [answerTypeId])
    if (typeName['type_name'] === '1-7') {
        return ['1', '2','3','4','5','6','7'];
    } else if (typeName['type_name'] === 'true/false') {
            return ['true', 'false'];
    }
    else return [];
}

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