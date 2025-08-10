const { execute, fetchFirst, fetchAll } = require('./utils/sql');
const { ButtonBuilder, ActionRowBuilder, ButtonStyle } = require('discord.js');
const db = require('./utils/database');
const moment = require('moment');

const surveySession = new Map();

async function replyErrorMessage(interaction, error) {
    console.log('Error during the survey:', error);
    if (interaction.deferred || interaction.replied) {
        await interaction.editReply({
            content: 'An error occurred during the survey. Please try again later.',
            components: []
        });
    } else {
        await interaction.reply({
            content: 'An error occurred during the survey. Please try again later.',
            components: []
        });
    }
}

async function startSurvey(interaction) {
    const surveyNumber = interaction.customId.split("_").at(-1)
    if (!isNaN(parseInt(surveyNumber))) {
        const { student_id } = await fetchFirst(db, 'SELECT id AS student_id FROM gamification_student WHERE student_discord_id = ?', [interaction.user.id]);
        const { has_responded } = await fetchFirst(db, 'SELECT EXISTS(SELECT 1 FROM questionnaire_hasresponded WHERE student_id = ? AND survey_id = ?) AS has_responded', [student_id, surveyNumber])
        if (has_responded) {
            interaction.editReply({
                content: 'You have already filled out this survey. Thank you for your participation!',
                components: [],
            })
            deleteMessage(interaction.user, interaction.message.id)
        }
        await initializeUserSession(interaction.user.id, surveyNumber);
        await sendNewQuestion(interaction.user, interaction.message.id);
    
    } else {
        interaction.reply("This does not seem to be connected to a valid survey, please contact the page administrator.")
    }
}

async function registerAnswer(interaction) {
    await temporarilyStoreAnswers(interaction.user.id, interaction.customId);
    await updateSurveyProgress(1, interaction.user.id);
    await sendNewQuestion(interaction.user, interaction.message.id);
}

async function goBack(interaction) {
    await updateSurveyProgress(-1, interaction.user.id)
    await sendNewQuestion(interaction.user, interaction.message.id);
}

async function initializeUserSession(userId, surveyNumber) {
    return getAllQuestions()
        .then(q => shuffleArray(q))
        .then(q => surveySession.set(userId, {
            surveyNumber: surveyNumber,
            questionList: q,
            currentIndex: 0,
            answers: new Map(),
        }));
}

async function getAllQuestions() {
    return fetchAll(db, 'SELECT * FROM questionnaire_question WHERE included = ?', [true])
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

async function getUserSession(userId) {
    const session = surveySession.get(userId);
    return {
        surveyNumber: session.surveyNumber,
        questionList: session.questionList,
        currentIndex: session.currentIndex,
        answers: session.answers,
        session
    }
}

async function temporarilyStoreAnswers(userId, customId) {
    const answer = customId.split("_")[1]
    const { questionList, currentIndex, answers } = await getUserSession(userId);
    const currentQuestionId = questionList[currentIndex]['id'];

    answers.set(currentQuestionId, answer);
}

async function writeAnswersToDatabase(userId) {
    const { surveyNumber, answers } = await getUserSession(userId);
    const { student_id } = await fetchFirst(db, 'SELECT id AS student_id FROM gamification_student WHERE student_discord_id = ?', [userId]);
    const registrationTime = moment.utc().toISOString();

    await execute(db, 'INSERT INTO questionnaire_hasresponded (student_id, survey_id, timestamp) VALUES (?, ?, ?)', [student_id, surveyNumber, registrationTime])

    for (const [questionId, answer] of answers.entries()) {
        await execute(db, 'INSERT INTO questionnaire_answer (question_id, answer, student_id, survey_id) VALUES (?, ?, ?, ?)', [questionId, answer, student_id, surveyNumber]);
    }
}

async function updateSurveyProgress(delta, userId) {
    const { questionList, currentIndex, session } = await getUserSession(userId);
    const newIndex = currentIndex + delta;

    session.currentIndex = Math.max(0, Math.min(newIndex, questionList.length));

}

async function sendNewQuestion(user, messageId) {
    const { questionList, currentIndex, surveyNumber } = await getUserSession(user.id);
    const totalQuestions = questionList.length;

    if (currentIndex >= totalQuestions) {
        await writeAnswersToDatabase(user.id);
        user.send({
            content: 'Thank you for responding to this survey! Your input is greatly appreciated.'
        });
        
    } else {
        const currentQuestion = questionList[currentIndex];
        
        const components = await buildReactionRow(currentQuestion.answerTypeId);
        components.push(await buildNavigationRow(currentIndex, surveyNumber));

        await user.send({
            content: `Question ${currentIndex + 1} of ${totalQuestions}: ${currentQuestion.question}`,
            components: components
        });
    }
    await deleteMessage(user, messageId);
}

async function deleteMessage(user, messageId) {
    const channel = await user.createDM();
    try {
        await channel.messages.delete(messageId);
    } catch (err) {
        console.log("Could not delete the message:", err)
    }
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

        // Can only have 5 buttons in one row, but put 4 so it looks nicer on mobile
        if ((index + 1) % 4 === 0 || index === reactions.length - 1) {
            // Can only have 4 rows including navigation row in one message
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

async function buildNavigationRow(currentIndex, surveyNumber) {
    return new ActionRowBuilder()
            .addComponents(
                new ButtonBuilder()
                    .setCustomId('back')
                    .setLabel('Go back')
                    .setStyle(ButtonStyle.Secondary)
                    .setDisabled(currentIndex === 0),
                new ButtonBuilder()
                    .setCustomId(`restart_survey_${surveyNumber}`)
                    .setLabel('Restart')
                    .setStyle(ButtonStyle.Danger)
            );
}

async function getReactionsForAnswerType(answerTypeId) {
    const { type_alternatives } = await fetchFirst(db, `SELECT type_alternatives FROM questionnaire_answertype WHERE id = ?`, [answerTypeId])
    return type_alternatives.split(" ")
}

module.exports = { startSurvey, registerAnswer, goBack, replyErrorMessage }