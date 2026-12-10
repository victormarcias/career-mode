---
name: reply
description: Draft the user's reply to a recruiter who wrote first (a "passive contact", on a platform or by email) from the Proposal Reply Message, and log the contact in the Calendar. With --short, the message as it is; otherwise the same message adapted to answer what the recruiter asked. Use whenever the user pastes a recruiter's message, says "a recruiter wrote to me" or "reply that I'm interested", or invokes /reply.
model: sonnet
metadata:
  author: Victor Marcias
---

# Reply to a recruiter

The user pastes a message from a recruiter who wrote first (and maybe their
profile link). Draft the reply, log it in the Calendar, done. The user sends the
reply. Not for JD Posts the user applies to: those are `/apply-pending`'s.

**Never do anything on the platform** (LinkedIn, etc.): reading is fine, so the
recruiter's profile link may be read, but nothing is sent, liked or connected.
A JD on the company's own site, or the company's website, can be read with
WebFetch.

## 1. The reply

Always start from the **📝 Proposal Reply Message** in `profile/outreach.md`, in
the language of the recruiter's message (or the one the user asks for), with the
recruiter's first name and the role filled in. Never write the reply from
scratch, even when the user asks for it shorter or more casual: trim the
template instead. If it's still the example's placeholder, ask the user to write
it first (`profile/README.md` explains how).

**An AI interview.** When the recruiter's process includes an interview with no
person on the other side (a live AI interviewer or screening bot, or a one-way
recorded video interview), the reply is the **📝 No AI Interviews Message**
instead, as it is, with the recruiter's first name; nothing else from this
section applies. A static "send a video" ask is not one: it gets the Intro video
link (the `INTRO_VIDEO_URL` setting). The Calendar logs the passive message and
then a `rejection` with the note `❌ Reason: AI interview, withdrew.`

What the recruiter asks (English level, CV, availability...) is **always**
answered, in one short line, in both modes. Something the profile can't answer:
ask the user. The CV is never attached, even when they ask for it attached: give
the direct link from `profile/profile.md` (Basics → Website / CV, the `/cv`
one), so the user attaches nothing and a recruiter who writes back about it is a
real person.

- **`--short`:** the template plus only those answers.
-  **Default:** also, for the technologies they name, only those, each with what
  `profile/profile.md` backs (years, where). A technology the profile doesn't
  cover is left out and mentioned to the user.

**It must not sound written by an AI.** Whatever is added sounds like the
template around it, as the user would type it: plain, short sentences, no lists,
no em dashes, no buzzwords or flattery ("excited", "passionate", "leverage",
"I'd love to"), and no echoing the recruiter's phrasing back.

The salary and the email come from `profile/profile.md` at run time (Work
preferences, Basics), not from memory. For a local role (an employee in the
user's country, paid in local currency, or a recruiter asking for a gross
monthly figure), use the local figure, drop the contractor (USD) clause and say
"net".

Show the reply as a copyable block. Before it, at most three lines: the company
(agency or direct employer, from its website), the terms, and any red flag (not
remote, local pay well under the range, unpaid test, closed JD). If it's to say
no, write a short polite decline instead.

## 2. The Calendar

Through the API at `http://localhost:8333` (`./start.sh` if it doesn't answer),
with `curl -s -H 'Content-Type: application/json'`:

1.  **Company:** find it in `GET /api/companies`, or `POST` it (`name`,
   `companyType` `agency`, or `client` for a direct employer, `website`, a
   one-line `notes` of what it does, `applicationLink` the JD link when the
   message gives one). An existing company gets the JD link as `applicationLink`
   when it has none, and the recruiter (their profile link, else their email,
   else their name) added to its `recruiters` (`PATCH /api/companies/<id>`;
   `recruiters` takes the full list).
2.  **Event, one per conversation:** `GET '/api/events?companyId=<id>'`. A
   `passive_message` from the same recruiter in the last 7 days is the same
   thread: `PATCH` its `notes` adding this message the way `AGENTS.md` (Data)
   says for a later one (nothing if it's the same message). Otherwise
   `POST /api/events` with `event: 'passive_message'`, today's `date`, the
   `companyId`, `jdUrl` when the message gives a JD link (also `PATCH` it onto
   an existing event that lacks it), and `notes` in the format of `AGENTS.md`
   (Data): what the message says (where it came from, the role and its terms)
   and what the reply says (the salary given, the English level, the CV link).
3.  **A declined AI interview only:** `POST /api/events` with
   `event: 'rejection'`, the same `companyId`, today's `date`, `time` now, and
   `notes` `❌ Reason: AI interview, withdrew.`

Then show the draft. Say what was saved only if something failed. Nothing is
sent and nothing is committed.
