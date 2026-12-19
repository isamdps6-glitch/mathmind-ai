# Overview and plan setup

The root URL opens Overview. New students can build a plan through three steps:
their optional starting Math score, goal and test date; learning approach and
focus domains; then daily time and available weekdays. The introduction saves
atomically through the existing student-token boundary. Starting scores are
self-reported references stored separately from official-score anchors. They
are not treated as verified scores or converted into predictions.

Balanced plans combine practice and lessons. Foundations plans allocate more
lesson time. Pacing plans link to short timed topic tests with the selected topic,
skill, duration and length prefilled. Focus domains are prioritised within the
existing evidence-based skill ordering; they do not erase other domains or BKT.
All planned work respects the student's daily time budget.

Returning students see their saved goal, starting reference, routine, observed
practice coverage and next session. Adjusting or saving an unfinished setup does
not replace the server plan until Generate is selected. Incomplete drafts stay
in the current browser tab; save failures retain form values. Existing study
settings are used to prefill the introduction, and records remain intact.

Main navigation prioritises Overview, plan, practice, tests, review, lessons and
progress. Diagnostic, sources, insights and research remain in Resources &
research. Human-readable skill names replace internal slugs in plans and review.
Technical model claims remain documented without dominating the study flow.

Existing production authentication is not changed. Overview identifies a shared
public preview deployment and asks for example metrics there. Participant
connection remains available for deployments using individually issued tokens.
The full introduction and learning flows are tested on isolated staging; public
production verification does not extract student records.
