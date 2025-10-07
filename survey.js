const { execute, fetchFirst, fetchAll } = require('./utils/sql');
const { ButtonBuilder, ActionRowBuilder, ButtonStyle } = require('discord.js');
const db = require('./utils/database');
const moment = require('moment');

const surveySession = new Map();

async function replyToInteraction(interaction, content, components) {
    if (interaction.deferred || interaction.replied) {
        await interaction.editReply({
            content: content,
            components: components
        });
    } else {
        await interaction.reply({
            content: content,
            components: components
        });
    }
}

async function startSurvey(interaction, surveyNumber) {
    if (!isNaN(parseInt(surveyNumber))) {
        const { student_id } = await fetchFirst(db, 'SELECT id AS student_id FROM gamification_student WHERE student_discord_id = ?', [interaction.user.id]);
        const { has_responded } = await fetchFirst(db, 'SELECT EXISTS(SELECT 1 FROM questionnaire_hasresponded WHERE student_id = ? AND survey_id = ?) AS has_responded', [student_id, surveyNumber])
        if (has_responded) {
            replyToInteraction(interaction, "You have already filled out this survey. Thank you for your participation!", []);
            return
        }
        await initializeUserSession(interaction.user.id, surveyNumber);
        await sendNewQuestion(interaction, surveyNumber);
    
    } else {
        replyToInteraction(interaction, "This does not seem to be connected to a valid survey, please contact the page administrator.", [])
    }
}

async function isDeadlinePassed(surveyNumber) {
    const { scheduled_time } = await fetchFirst(db, 'SELECT scheduled_time FROM questionnaire_survey WHERE id = ?', [surveyNumber]);
    const diff = moment().diff(scheduled_time, "days");
    if (diff >= 3) {
        return true;
    }
    return false;
}

async function validateSurvey(interaction) {
    const surveyNumber = interaction.customId.split("_")[2];
    const deadlinePassed = await isDeadlinePassed(surveyNumber);

    if (deadlinePassed) {
        await replyToInteraction(interaction, "The reply window for this survey has unfortunately closed. Thank you for your participation so far, please wait for the next survey!", []);
        return
    }

    if (!interaction.customId.includes('restart_survey')) {
        const userSession = await getUserSession(interaction.user.id);
        if (userSession) {
            restartButton = new ActionRowBuilder()
                .addComponents(
                    new ButtonBuilder()
                        .setCustomId(`start_survey_${surveyNumber}`)
                        .setLabel('Start survey')
                        .setStyle(ButtonStyle.Primary)
                    );
            await replyToInteraction(
                interaction,
                "It seems you're already filling out a survey. Please finish that before starting this one.",
                [restartButton]
            )
            return
        }
    }
    startSurvey(interaction, surveyNumber);
}

async function registerAnswer(interaction) {
    const answerNumber = interaction.customId.split("_")[1];
    const surveyNumber = interaction.customId.split("_")[2];

    const deadlinePassed = await isDeadlinePassed(surveyNumber);

    if (deadlinePassed) {
        await replyToInteraction(interaction, "The reply window for this survey has unfortunately closed. Thank you for your participation so far, please wait for the next survey!", []);
        return
    }

    const userSession = await getUserSession(interaction.user.id);
    
    if (userSession) {
        await temporarilyStoreAnswers(userSession, answerNumber);
        await updateSurveyProgress(1, interaction.user.id);
        await sendNewQuestion(interaction, surveyNumber);
    } else {
        restartButton = new ActionRowBuilder()
            .addComponents(
                new ButtonBuilder()
                    .setCustomId(`start_survey_${surveyNumber}`)
                    .setLabel('Start survey')
                    .setStyle(ButtonStyle.Primary)
                );
        await replyToInteraction(interaction, "It seems your session has expired. Please try again.", [restartButton]);
    }
}

async function goBack(interaction) {
    const surveyNumber = interaction.customId.split("_")[1];

    const deadlinePassed = await isDeadlinePassed(surveyNumber);

    if (deadlinePassed) {
        await replyToInteraction(interaction, "The reply window for this survey has unfortunately closed. Thank you for your participation so far, please wait for the next survey!", []);
        return
    }

    const userSession = await getUserSession(interaction.user.id);
        
    if (userSession) {
        await updateSurveyProgress(-1, interaction.user.id)
        await sendNewQuestion(interaction, surveyNumber);
    } else {
        restartButton = new ActionRowBuilder()
            .addComponents(
                new ButtonBuilder()
                    .setCustomId(`start_survey_${surveyNumber}`)
                    .setLabel('Start survey')
                    .setStyle(ButtonStyle.Primary)
                );
        await replyToInteraction(interaction, "It seems your session has expired. Please try again.", [restartButton]);
    }
}

async function initializeUserSession(userId) {
    return getAllQuestions()
        .then(q => shuffleArray(q))
        .then(q => surveySession.set(userId, {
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
    if (session) {
        return {
            questionList: session.questionList,
            currentIndex: session.currentIndex,
            answers: session.answers,
            session
        };
    } else {
        return null;
    }
}

async function temporarilyStoreAnswers(userSession, answerNumber) {
    try {
        const { questionList, currentIndex, answers } = userSession;
        const currentQuestionId = questionList[currentIndex]['id'];

        answers.set(currentQuestionId, answerNumber);
    } catch (err) {
        console.log("An error occured when temporarily storing answer: ", err, questionList, currentIndex, answers);
        throw err;
    }
}

async function writeAnswersToDatabase(userId, surveyNumber) {
    const { answers } = await getUserSession(userId);
    const { student_id } = await fetchFirst(db, 'SELECT id AS student_id FROM gamification_student WHERE student_discord_id = ?', [userId]);
    const registrationTime = moment.utc().toISOString();

    await execute(db, 'INSERT INTO questionnaire_hasresponded (student_id, survey_id, timestamp) VALUES (?, ?, ?)', [student_id, surveyNumber, registrationTime])

    for (const [questionId, answer] of answers.entries()) {
        await execute(db, 'INSERT INTO questionnaire_answer (question_id, answer, student_id, survey_id) VALUES (?, ?, ?, ?)', [questionId, answer, student_id, surveyNumber]);
    }

    surveySession.delete(userId);
}

async function updateSurveyProgress(delta, userId) {
    const { questionList, currentIndex, session } = await getUserSession(userId);
    const newIndex = currentIndex + delta;

    // Allow length as the final index to indicate end of survey.
    session.currentIndex = Math.max(0, Math.min(newIndex, questionList.length));

}

async function sendNewQuestion(interaction, surveyNumber) {
    const userId = interaction.user.id;
    const { questionList, currentIndex } = await getUserSession(userId);
    const totalQuestions = questionList.length;

    if (currentIndex >= totalQuestions) {
        await writeAnswersToDatabase(userId, surveyNumber);
        await replyToInteraction(
            interaction,
            "Thank you for responding to this survey! Your input is greatly appreciated.",
            []
        );
        
    } else {
        const currentQuestion = questionList[currentIndex];
        
        const { reactions, description } = await getReactionsAndDescriptionForAnswerType(currentQuestion.answerTypeId, surveyNumber);
        const components = await buildReactionRow(reactions, surveyNumber);
        components.push(await buildNavigationRow(currentIndex, surveyNumber));

        await replyToInteraction(
            interaction, 
            `Question ${currentIndex + 1} of ${totalQuestions}: \n${description}\n\n${currentQuestion.question}`,
            components
        );
    }
}

async function buildReactionRow(reactions, surveyNumber) {
    const rows = [];
    let currentRow = new ActionRowBuilder();

    reactions.forEach((reaction, index) => {
        let reactionButton = new ButtonBuilder()
            .setCustomId(`answer_${reaction}_${surveyNumber}`)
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
                    .setCustomId(`back_${surveyNumber}`)
                    .setLabel('Go back')
                    .setStyle(ButtonStyle.Secondary)
                    .setDisabled(currentIndex === 0),
                new ButtonBuilder()
                    .setCustomId(`restart_survey_${surveyNumber}`)
                    .setLabel('Restart')
                    .setStyle(ButtonStyle.Danger)
            );
}

async function getReactionsAndDescriptionForAnswerType(answerTypeId) {
    const { type_alternatives, type_description } = await fetchFirst(db, `SELECT type_alternatives, type_description FROM questionnaire_answertype WHERE id = ?`, [answerTypeId])
    return {
        reactions: type_alternatives.split(" "),
        description: type_description
    }
}

module.exports = { validateSurvey, registerAnswer, goBack, replyToInteraction }