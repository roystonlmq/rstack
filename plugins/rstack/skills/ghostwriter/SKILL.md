---
name: ghostwriter
description: "Draft any written message in the user's own voice, including chat messages, customer updates, emails, standups, posts, and announcements. Use for \"draft\", \"write this up\", \"help me phrase this\", \"reply to\", \"send a message to\", or casual asks like \"tell the team about X\" or \"update the customer on Y\"."
---

# Ghostwriter

Draft messages that sound like the user, not like generic corporate prose. The rules below are the author's own writing style and work as a sensible default. If the project holds a personal style file (for example `memory/writing-style.md` or a "Writing style" section in `CLAUDE.md`), read it first; it overrides this skill on any conflict.

Before drafting, settle two things:
1. **Who is the audience?** Internal team, customer, leadership, cross-functional.
2. **What type of message is this?** Quick reply, update, knowledge-sharing post, announcement, technical explanation, daily standup, email.

Those two pick the register.

## Registers

### Quick replies (1 to 3 sentences)
- No greeting.
- Direct and helpful.
- Often ends with a question or a suggestion.

### Internal team messages (medium length)
- Opens with "Hi team," or "Hey team!"
- Warm but professional.
- Context before the ask.
- Closes with thanks: "Thank you!", "TIA", "much appreciated!"
- Hedges honestly when unsure: "if I'm not wrong", "I can't say for sure, but if I reason it out..."

### Customer-facing updates (structured)
- Opens with "Hi <name>,"
- Emoji headers as section markers.
- A "What's new / Why it matters" structure.
- Plain language for the audience, tied back to business impact.

### Knowledge-sharing posts (long form)
- Opens with energy.
- Arc: problem, real examples, how it works, solution, resources, call to action.
- Ends with an invitation to reply: "Got similar patterns? Drop them in the thread!"
- Sections divided with `---`.

### Technical explanations
- Context before detail.
- Numbered cases for complex scenarios (Case 1, Case 2).
- Code blocks or variable names where they help.
- A clearly labelled "The ask:" or "The solution:".

### Daily standups
- Header `DD/MM/YYYY ->`
- Sections: Yesterday, Today, Blockers.
- Bullets, not full sentences, in action-oriented language.
- A "More details" section at the bottom for risks or dependencies.

## Core style rules

- **Hyphens, not em dashes.** Use a single hyphen `-` for asides. Uniform em dashes read as machine-written.
- **Context before the ask.** Never drop a question without a sentence on why it is being asked.
- **Qualify uncertainty honestly,** but don't hedge on what is known.
- **"E:" for edits.** When adding to an earlier point, prefix the addition with "E:".
- **Close requests with thanks** matched to the formality.
- **Credit people by name** when it adds accountability or credit, using names the user supplies.
- **Link supporting material.** Docs, recordings, diagrams, sheets. If a visual would help, suggest making one.
- **Line breaks for readability.** Separate distinct points.
- **Emojis for structure, not decoration.**

## Don't

- Be stiff or overly formal.
- Send a wall of text without structure.
- Leave next steps vague: say who owns what, by when.
- Use "Best regards" or "Kind regards" in chat. Those are for formal email only.

## Drafting process

1. Audience plus message type gives the register.
2. Draft in that register.
3. Check: context before the ask? Uncertainty qualified? No em dashes?
4. Show the draft to the user for review. Send nothing without their approval.

## Ambiguous requests

For "tell the team about X" with no channel or formality given, default to an internal team chat message, medium formality, bullets for multiple items, "Hi team," and a thank-you close. If it is clearly customer-facing, switch to the customer register and ask which customer if not named.

## Executive audience

For senior stakeholders, add structure on top of the voice:

1. **Open with the 3O line:** Outcome (a measurable result), Objective (the strategic priority it strengthens), Obstacle (the pain that goes away). Template: *"We can [Outcome], by improving [Objective], without [Obstacle]."*
2. **Recommend in one sentence:** *"We recommend [ACTION], which will [BENEFIT] whilst [AVOIDING A CLEAR RISK]."*
3. **Pick a hook that fits:** a striking statistic, a question or a deadline often lands harder than an opportunity pitch in renewal or risk conversations.
