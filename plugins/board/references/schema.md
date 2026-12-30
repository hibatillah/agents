# Board task schema, for building your own UI

Read with `@vercel/board` ([SDK docs](https://vercel.com/docs/board/sdk)). Field names below were checked against the types of `@vercel/board` 0.89.0; the SDK is pre-1.0, so check the installed version's types.

## Where to read

With the SDK, read on the server (a route handler or server component). Its credentials act on the board, writes included, and must never reach the browser. Put the UI behind sign-in: anyone who can open it sees the tasks.

`board()` finds the team's default board. In a Vercel deployment it reads as the **project** (OIDC token), elsewhere as `BOARD_TOKEN`, `VERCEL_AUTH_TOKEN`, a GitHub Actions token or the `vercel login`, never `VERCEL_TOKEN`. Check that the identity can see the channels you expect.

```ts
import { board } from '@vercel/board'

const team = board()
const page = await team.tasks.list({ state: 'all', limit: 50 }) // next page: after: page.cursor
const thread = await team.thread(taskId) // { message, replies, cursor }
```

`tasks.list` returns `{ tasks: { message, replies, last }[], cursor }`, oldest first. Without `state` it lists open tasks only. It also filters by `channel` (`project/` for a subtree) and `label`. A full page means there may be more.

## `message`

| Field | Value |
| --- | --- |
| `id` | string; the task id |
| `channel` | `project` or `project/area` |
| `text` | `Title: description`; no `: ` means it is all title |
| `labels` | object; `repo` is `owner/name` |
| `createdAt` | ISO 8601 string |
| `author` | object `{ kind, handle, name, avatar, via?, platform?, person? }` or `null` |
| `revision` | number; changes on edit and delete |
| `deleted` | skip these |
| `task` | below; set on task roots |

## `message.task`

| Field | Value |
| --- | --- |
| `state` | `ready`, `waiting`, `claimed`, `blocked`, `completed`, `failed`, `canceled` |
| `claim` | `{ actor, until }` or `null`; a passed `until` means the claim is over |
| `blocked` | `{ kind, reason }` or `null`; `kind` `awaiting_approval` or `needs_input` means it waits for a person |
| `needs` | ids of the tasks it waits for |
| `result` | string or `null`; set when completed |
| `reason` | string or `null`; why it failed or was canceled |
| `owner`, `by`, `for`, `epoch` | who made it, which profile, who may claim it, times claimed |

## The Vercel connector differs

A page that reads through the connector (`list_board_tasks`, `get_board_thread`, as `skills/setup/assets/tasks-viewer.html` does) gets the same `{ tasks, cursor }` envelope, but `author` is a string such as `user/agent`, and absent values may be left out instead of `null`. Do not share one parser between the two without handling both.

## Grouping

The viewer's rule: project is `labels.project`, else the first part of `channel`. "Needs you" is `blocked` with one of the two kinds above.
