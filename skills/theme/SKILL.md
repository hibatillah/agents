---
name: theme
description: Show or switch the desktop theme (dithered-blue, cobalt, off)
argument-hint: "[theme-name | off]"
disable-model-invocation: true
---

The plugin's hooks module answers this command and switches the theme itself.

If you are reading this text, the hooks module did not answer. Tell the user that theme switching did not run, and that the `theme` setting in the plugin's config still changes the theme for new sessions. Do nothing else.
