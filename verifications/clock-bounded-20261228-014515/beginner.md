# From a Captured Event to a Useful Onboarding Measurement

Research date: 2026-12-28

## The question after logout

Our earlier analytics coverage treated logout as an identity boundary: activity from the next person using a shared browser should not casually be attributed to the previous person. It also warned that resetting an analytics identity is not proof of token revocation, historical-data deletion, or background-work cancellation. That was a boundary lesson, not an application test.

This installment adds a different question: even if an event has been captured and associated with someone, what would make it useful evidence that onboarding worked? We will separate three ideas: recording an action, associating records with a person, and defining a meaningful product outcome. The example and measurement rules below are proposals, not observations from a deployed application.

No application or hardware experiments were executed.

## One hypothetical journey

Imagine a small project-planning app. Maya visits its welcome page, creates an account, starts a workspace, and saves her first project. The product team wants to know whether newcomers reach something useful, rather than merely whether they click through a tutorial.

For this example, propose three named events: `onboarding_started`, `workspace_created`, and `first_project_saved`. An event is a record describing an occurrence. These names are illustrative choices, not PostHog's required vocabulary. Place the first at the beginning of the intended flow; propose recording the others only after the app confirms the corresponding operation succeeded.

That last choice matters. A click on “Save” and a successfully saved project answer different questions. Our proposed outcome is the saved project. A click could be useful for diagnosing friction, but it would not, by our definition, count as completing onboarding.

## Layer one: capture is not a delivery receipt

PostHog's capture documentation presents `capture` as a way to send custom events. Its Python example specifically says that events captured without context or an explicit `distinct_id` are personless and receive an automatically generated identifier. That is a statement about this documented example, not a universal promise about every SDK's anonymous-user behavior. [R01]

A `distinct_id` is an identifier used in the analytics identity flow. For a beginner, the essential distinction is that an event name describes what happened, while an identifier helps distinguish whose activity is being represented. The identity documentation describes linking anonymous and identified records when identification occurs. [R02]

In Maya's hypothetical app, calling an event-recording function would show an implementation attempt, if we inspected or executed it. We have done neither. Even seeing a call in source code would not by itself demonstrate that the intended event arrived in the correct project or appeared in a query. A proposed later verification should check both the placement of the call and the resulting record. This is a testing recommendation, not a claim about verified delivery or retry behavior.

## Layer two: identity connects records, not product value

The identification documentation describes an anonymous ID stored locally when someone first visits a site or app. Its identification example explains merging the anonymous person into an identified person, linking the IDs so that lookup by either can surface event history from before and after login. [R02]

Applied as a hypothetical design, Maya might begin anonymously and later be associated with a stable account identifier after signing in. That could let a developer connect the beginning of her journey with later activity. The documentation supports the purpose of that linkage; it does not prove that our imaginary app implemented it correctly. [R02]

Do not mix the Python personless example with the browser identification explanation and assume they describe one interchangeable sequence. The collected excerpts concern different contexts. Nor does linked history establish that every future event, another device, or a background worker will carry the intended identity. Those deployment details remain unverified.

If Maya logs out and someone else uses the browser, the previous installment's identity-boundary concern returns. This investigation did not establish detailed reset behavior: the quoted reset material was only a section link. We therefore retain logout handling as something to verify, not a newly demonstrated guarantee.

## Layer three: define the question before calculating

Here is a proposed measurement contract for the team: “Among newly registered accounts in a chosen week that also recorded an onboarding start, what proportion saved a first project within seven days of that start?” A contract means an agreed rule for interpreting the records, not a PostHog feature demonstrated here.

The denominator would be eligible accounts that started; the numerator would be those accounts meeting the saved-project rule within the window. Count each account once. Explicitly leave anonymous starters who never register outside this particular measure, and consider a separate question about them. These are deliberate analytical choices: a visitor-to-signup question needs a different starting population.

Consider why the layers cannot substitute for one another. Three events from Maya do not mean three successful newcomers. Linking her anonymous and signed-in activity does not prove she saved anything. A saved-project event does not establish lasting satisfaction. The proposed seven-day result is a limited onboarding indicator, not proof of retention, revenue, or causation.

Before relying on it, propose checking event timing, repeated submissions, account linkage, and whether the saved-project event really corresponds to a completed save. Also agree how to handle late arrivals and incomplete observation windows. These are unresolved implementation and analysis questions, not problems this report claims to have diagnosed.

## The practical takeaway

Use three separate questions in a review: Did the intended record arrive? Is it associated with the intended identity? Does our agreed rule turn those records into an answer worth acting on?

The evidence here supports documented capture usage and identity-linking behavior, with SDK-specific limits. [R01][R02] The onboarding contract is our explicitly proposed next step. Keeping those categories separate helps a developer avoid presenting a plausible chart as proof of a working integration—or presenting a working integration as proof that the product is useful.
