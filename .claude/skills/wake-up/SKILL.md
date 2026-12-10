---
name: wake-up
description: "The morning routine in one command: bring the chat group's links into Pending (/links-inbox), apply to everything pending (/apply-pending) and digest the email (/digest-email). Use whenever the user invokes /wake-up or asks to start the day."
model: haiku
metadata:
  author: Victor Marcias
---

# Wake up

One command, three steps, in this order, each through the Skill tool and with
the days or `--verbose` the user gave passed on:

1. `/links-inbox`, to queue the new links of the user's chat group. If it stops
   (no credentials, not signed in, the bot is busy), say so in one line and go
   on.
2. `/apply-pending`, to work through the whole queue.
3. `/digest-email`, for the mailbox.

End with what those skills end with (the applications table and the email
table), and nothing else. Both are tables drawn as aligned text inside a
```` ```diff ```` block, painted by what the user has to do: red (`- `) when
they must act, green (`+ `) when it is done, no color for the rest. Then
anything that was done wrong in the run. Nothing is committed.
