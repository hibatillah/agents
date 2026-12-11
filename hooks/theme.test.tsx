import { expect, test } from 'claude-code/testing'

const start = async ($: any, on: any, options?: any) => {
  on('command.register', () => ({ value: { command: 'hibatillah:theme' } }))
  on('session.start', (_: unknown, e: any) => ({ cwd: e.cwd }))
  await $.session.start({ cwd: '/', surface: 'desktop', isInteractive: true })
}

test('the theme command lists themes and rejects an unknown name', async ($, on) => {
  const sets: unknown[] = []
  on('theme.set', (_, e) => (sets.push(e), { value: { isDrawn: true, requestId: 'test' } }))
  await start($, on)
  expect(sets.length).toBe(1)

  const list = await $.command.run({ command: 'hibatillah:theme', args: '' } as never)
  expect(JSON.stringify(list)).toContain('cobalt')
  const bad = await $.command.run({ command: 'hibatillah:theme', args: 'nope' } as never)
  expect(JSON.stringify(bad)).toContain('No theme named')
})

test('switching sets the theme and saves the setting', async ($, on) => {
  const sets: any[] = []
  const saved: any[] = []
  on('theme.set', (_, e) => (sets.push(e), { value: { isDrawn: true, requestId: 'test' } }))
  on('config.set', (_, e) => (saved.push(e), { value: e.value }))
  await start($, on)

  await $.command.run({ command: 'hibatillah:theme', args: 'cobalt' } as never)
  expect(sets.at(-1).backdrop.scene).toBe('cobalt')
  expect(saved[0]).toMatchObject({ key: 'hibatillah.theme', value: 'cobalt' })
})
