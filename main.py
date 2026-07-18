# This example requires the 'message_content' intent.

import discord
from discord.ext import commands
from discord import app_commands

from dotenv import load_dotenv
import os
import re

async def help_command(message):
    await message.channel.send('Commands:\n!help\nTBD...')

def read_codes():
    msg = ""
    try:
        with open("codes.txt") as f:
            msg = "".join(f.readlines())
    except:
        msg = "There was a problem generating codes"
    return msg

async def show_codes(message):
    msg = read_codes()
    await message.channel.send(msg)

def update_code_file(door, code):
    msg = ""
    status = True
    old_code = ""
    try:
        with open("codes.txt") as f:
            for line in f.readlines():
                if re.match(f"^{door}:.*", line) != None:
                    matches = re.findall(r"\d{6}", line)
                    old_code = matches[0] if len(matches) == 1 else ""
                    msg += f"{door}: {code}\n"
                else:
                    msg += line
        
        with open("codes.txt", "w") as f:
            f.write(msg)
    except:
        status = False
        msg = "There was a problem updating the code file."
    msg = f"Changing door {door} code to {code}"
    return msg, status, old_code


def update_code(door, code):
    if door not in '123456' or len(door) > 1:
        return "incorrect door number", False, ""
    if re.match(r"^[0-9]{6}$", code) == None:
        return "incorrect door code", False, ""
    
    msg, status, old_code = update_code_file(door,code)
    return msg, status, old_code

class Client(commands.Bot):
    async def on_ready(self):
        print("logged in")

    async def on_message(self, message):
        if message.author == self.user:
            return

def read_code_list() -> dict[str, int]: 
    values = {}
    with open("codes.txt") as f:
        for line in f.readlines():
            if re.match(r'^\d:', line) != None:
                nums = re.findall(r'\b\d{6}\b', line)
                num = nums[0] if len(nums) > 0 else ''
                if num != '' and num not in values:
                    values[num] = 1
                elif num in values:
                    values[num] += 1
    return values

async def secure_base_codes(message: discord.Message, code_list: dict[str, int]):
    msg = re.sub(r'[^\d]', '', message.content, count=0)
    #print(f"'{message.content}', -> '{msg}'")
    for code in list(code_list.keys()):
        if code in msg:
            await message.reply(f'<@{message.author.id}> This message contains base codes dumbass')
            await message.delete()
            return

def role_check(interaction: discord.Interaction, ALLOWED_ROLES: list[str]):
    roles = list(map(lambda x: str(x.id), interaction.user.roles))
    for role in roles:
        if role in ALLOWED_ROLES:
            return True
    return False

def main():
    load_dotenv('.env')
    TOKEN = os.getenv('bot_token')
    SERVER_ID = os.getenv("server_id")
    ALLOWED_ROLES = os.getenv('allowed_roles').split(',')
    code_list = read_code_list()

    intents = discord.Intents.all()
    bot = commands.Bot(command_prefix="£", intents=intents)
    server_id = discord.Object(id=SERVER_ID)
    #command_role = discord.Object(id=ALLOWED_ROLE)

    @bot.tree.command(name="codes", guild=server_id)
    async def codes(interaction: discord.Interaction):
        if role_check(interaction, ALLOWED_ROLES):
            await interaction.response.send_message(read_codes(), ephemeral=True)
        else:
            await interaction.response.send_message(":middle_finger:", ephemeral=True)

    @bot.tree.command(name="help", guild=server_id)
    async def print_help(interaction: discord.Interaction):
        if role_check(interaction, ALLOWED_ROLES):
            await interaction.response.send_message("**COMMANDS**\n\/codes\n```\nDisplays current basecodes and which door to use them on\n```\n\/change_code\n```\nUpdate code to a single door, use 000000 as a placeholder\n```\n**FUNCTIONALITY**\n- Removes messages if they contain basecodes\nAsk Prince if you have questions or find something noteworthy.", ephemeral=True)
        else:
            await interaction.response.send_message(":middle_finger:", ephemeral=True)
    
    @bot.tree.command(name="change_code", guild=server_id)
    async def change_code(interaction: discord.Interaction, door: str, code: str):
        if role_check(interaction, ALLOWED_ROLES):
            msg, status_ok, old_code = update_code(door, code)
            if status_ok:
                if old_code in code_list and code_list[old_code] == 1:
                    code_list.pop(old_code)
                elif old_code in code_list:
                    code_list[old_code] -= 1
                if code in code_list:
                    code_list[code] += 1
                else:
                    code_list[code] = 1
            #print(code_list)
            await interaction.response.send_message(msg, ephemeral=True)
        else:
            await interaction.response.send_message(":middle_finger:", ephemeral=True)
    

    @bot.event
    async def on_ready():
        lst = await bot.tree.sync(guild=server_id)
        print("synced", lst)
        print(code_list.keys())

    @bot.event
    async def on_message(message: discord.Message):
        if message.author == bot.user:
            return
        if re.match("@everyone", message.content) != None:
            await message.reply("Donkey")
        if str(message.guild.id) != SERVER_ID:
            #print(message.content)
            return
        if re.match(r'^.*\d.*\d.*\d.*$', message.content) != None:
            await secure_base_codes(message, code_list)
        
        
    bot.run(TOKEN)


if __name__ == "__main__":
    try:
        main()
    except:
        print("err")

