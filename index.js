const fs = require('node:fs');
const path = require('node:path');
const { Client, Collection, Events, GatewayIntentBits } = require('discord.js');
const { token } = require('./config.json');
const { Console } = require('node:console');
const db = require('./utils/database');
const { execute, fetchFirst } = require('./utils/sql');
const moment = require('moment');

const client = new Client({
    intents: [
        GatewayIntentBits.Guilds,
        GatewayIntentBits.GuildMessages,
        GatewayIntentBits.MessageContent,
		GatewayIntentBits.GuildMembers,
    ]
});

//---------------------------------------------- Points for messages -------------------------------------------------------------------------------
client.on(Events.MessageCreate, async message => {
	if(!message?.author.bot) {
        // Only give points for messages over 50 characters
        if (message.content.length >= 50) {
            // Only give points once every half minute
            let res = await fetchFirst(db, `SELECT last_message_time FROM gamification_student WHERE student_discord_id = ?`, [message.author.id]);
            console.log(res)
            if (res) {
                console.log("Success!")
                let lastMessageTime = res[`last_message_time`];
                
                if (lastMessageTime) {
                    let now = moment.utc();
                    let diff = now.diff(lastMessageTime, 'seconds');
                    if(diff < 30) {
                        return
                    }
                }
                // Update points and last message point time
                try {            
                    updatePoints = `UPDATE gamification_student SET student_total_points = student_total_points + 1, last_message_time = CURRENT_TIMESTAMP WHERE student_discord_id = ?`;
                    await execute(db, updatePoints, [message.author.id]);
                } catch (error) {
                    console.log(error);
                }
            }
        }
	}

} );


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
// 			console.log(`[WARNING] The command at ${filePath} is missing a required "data" or "execute" property.`);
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