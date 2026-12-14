# Launch a Haiku Claude session connected to the Discord channel,
# using the separate discord-haiku state folder (token + access list).
$env:DISCORD_STATE_DIR = "$HOME\.claude\channels\discord-haiku"
Set-Location "$HOME\na-claude-edition"
claude --model haiku --channels plugin:discord@claude-plugins-official
