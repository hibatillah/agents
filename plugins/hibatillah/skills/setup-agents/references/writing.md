# Writing for agents

For every file an agent reads: the marker block, rules, skills and subagents.

- **Say when to read it.** A description or a link line decides whether the agent opens the target. Name the paths or actions that call for it: "Read before adding a migration", not "database notes".
- **Count what always loads.** The marker block and each skill or subagent description cost context on every turn. Keep one trigger per case there and move detail behind a link.
- **State the wanted behaviour.** "Return errors with `fail()` from `src/lib/http.ts`", not "don't throw raw errors". Keep a ban only for a hard limit, and put the right action next to it.
- **One home per fact.** Write it once and link to it from everywhere else.
- **Write what looking around won't show:** the unwritten convention, the reason, the trap. Leave out what a linter or config file already states or enforces, and what the agent does by default. The commands in the marker block are the exception.
- **End each step with a check** that can be answered yes or no, and that covers everything: "every new route is mounted in `src/server.ts`", not "routes are set up".

For each sentence ask: would the agent act differently without it? If not, delete it.
