import type { Register } from 'claude-code'

import { THEMES } from './themes.js'

const OFF = 'off'
const DEFAULT = 'dithered-blue'
// A plugin's `userConfig` field is the settings row `<plugin>.<field>`.
const SETTING = 'hibatillah.theme'

export const register: Register = (on, options) => {
  // The `theme` setting picks the theme for each new session; /hibatillah:theme changes it.
  let current = String(options.theme ?? DEFAULT)

  const names = () => `${Object.keys(THEMES).join(', ')}, ${OFF}`

  on('session.start', async ($, e, next) => {
    // `off` sets nothing: clearing here would wipe a theme another plugin set.
    const theme = THEMES[current]

    if (theme !== undefined) {
      try {
        await $.theme.set(theme.look)
      } catch (error) {
        $.ui.log(String(error))
        $.ui.toast(`${current} theme refused: ${String(error)}`)
      }
    }

    return next(e)
  })

  // skills/theme/SKILL.md is the command (/hibatillah:theme); this hook answers it. It matches the prefixed name only, so the built-in /theme is left alone.
  on('command.run', async ($, e, next) => {
    if (e.command !== 'hibatillah:theme') {
      return next(e)
    }

    const name = e.args.trim()

    if (name === '') {
      return { text: `Theme: ${current}. Available: ${names()}.` }
    }

    const theme = THEMES[name]

    if (name !== OFF && theme === undefined) {
      return { text: `No theme named "${name}". Available: ${names()}.` }
    }

    try {
      if (theme === undefined) {
        await $.theme.clear()
      } else {
        await $.theme.set(theme.look)
      }
    } catch (error) {
      return { text: `The ${name} theme was refused: ${String(error)}` }
    }
    current = name

    // Keep the choice for new sessions by writing the same setting the picker edits.
    try {
      const saved = await $.config.set({ key: SETTING, value: name })

      if ('deny' in saved) {
        return { text: `Theme: ${name}, for this session only. The setting was not saved: ${String(saved.deny)}` }
      }
    } catch (error) {
      return { text: `Theme: ${name}, for this session only. The setting was not saved: ${String(error)}` }
    }

    return { text: `Theme: ${name}. Saved as the default for new sessions.` }
  })

  on('ui.render', { component: 'Backdrop' }, ($, e, next) => {
    const theme = THEMES[e.props.scene]

    if ((e.surface !== 'desktop' && e.surface !== 'mobile') || theme === undefined) {
      return next(e)
    }

    const { Svg } = $.ui.resolve(e)

    return <Svg source={theme.scene} alt={`${e.props.scene} theme backdrop`} isInteractive />
  })
}
