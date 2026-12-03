# Reflection

## Where the agent and skills helped

The grill was most useful when it made me explain what staff at the gym would actually need. The agent recommended rejecting all bookings once a class reached capacity. I wanted the front desk to have some discretion, so I chose to allow one extra booking after an explicit confirmation. I also chose a reusable class catalog over free-text session names and dropped member-overlap checking because the extra rules and tests were out of scope. Writing down why I made those choices gave me something concrete to check during implementation. I recorded six overrides in `9c1cadd`. [Grill transcript, lines 222](grill-transcript.md?plain=1#L222), [336](grill-transcript.md?plain=1#L336), and [386](grill-transcript.md?plain=1#L386).

The issue breakdown kept the work to eight issues. I could review the database foundation, the three management screens, and the booking rules in stages. A separate agent review helped catch cases I might have missed in a first pass, including two requests trying to create the same class type and a delete racing with another change (`786d4e8`, `f1d0af9)). The instructor work also included field-length checks after I had found the missing check in class types (`58920e6`, `91bc665`). By the end, the repo had 52 test functions, including integration tests that use an isolated MySQL database. The booking code also gave me a concrete example of how `FOR UPDATE` can keep two requests from making decisions about the same session at once (`7e63418`).

## Where the agent and skills misled me

The clearest example was a green test run that had silently skipped the MySQL test. I only noticed when I ran pytest myself and read the skip count. The fix made database tests run by default (`fb14175`). I also found that the raw issue breakdown left ordinary bookings available in the over-capacity workflow and omitted a dependency. Comparing that issue with the PRD caught both problems before implementation (`df2a62b`, `11b71e9`).

Requirements could also get lost between the discussion, the spec, and the code. The raw PRD left out the controllable clock. I added it during review, then caught the schedule still using MySQL’s `NOW()` instead of the app clock (`c2dce23`, `5bdbe63`, `a5baaef`). Another gap showed up when I tried to edit the end time of a session with a confirmed extra booking. The form rejected the edit because it counted the approved extra booking against ordinary capacity (`683cb15`). Running the app also exposed leftover coffee-shop navigation and a roster with timestamps from two different clocks (`c1c2c8b`, `b47e307`).

The workflow itself took some supervision. I had to specify which commit to review against so the review covered the changes I meant to check. I also pasted an answer into the wrong prompt during the grill. That made me pay closer attention to where I was entering decisions and what the agent was reviewing. [Issue 001 chat export, line 3627](../chat-history/05-issue-001.json#L3627) · [Grill transcript, line 168](grill-transcript.md?plain=1#L168).

## What I would do differently

Next time I’d put the non-negotiable rules in `AGENTS.md` during setup: parameterized SQL, no hard-coded secrets, one app clock, and server-side validation. I’d check each issue against the PRD before approving it and write tricky rules as worked examples. For the session-edit bug, my example would give a session capacity of three, fill the three ordinary spots, approve one extra booking, and then show that staff can still change the end time (`683cb15`).

I’d also run the app and tests myself after each issue, read the skip counts, and try at least one case outside the happy path. I’d add the seed reset command early so I could reproduce the same demo scenarios even after the original sessions had passed (`1237092`). The workflow helped me keep decisions, implementation, and evidence connected. It worked best when I treated each agent handoff as something I needed to verify.
