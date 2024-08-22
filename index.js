const Discord = require('discord.js');
const { token } = require('./config.json')
const client = new Discord.Client({
    intents: [
        Discord.GatewayIntentBits.Guilds,
        Discord.GatewayIntentBits.GuildMessages,
        Discord.GatewayIntentBits.MessageContent
    ],
});

// client.on("messageCreate", async (message) => {
     
//     console.log(message)

//     if (!message?.author.bot) {
//         message.channel.send(`ECHO ${message.content}`);
//     }
// });

client.login(token);