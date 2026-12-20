# Overview and plan setup

The root URL first requires individual sign-in. After sign-in it opens Overview.
New accounts start with fresh learning history and can build a plan through three steps:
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

Production uses mandatory individual accounts. No visitor is assigned the shared
default student's plan or history. Research participants can use the dedicated
sign-in option with their privately issued credentials. Full introduction and
learning flows passed staging browser checks; production registration, practice,
progress persistence and return sign-in passed using clearly labelled new QA
accounts. Existing student records were not extracted or changed for verification.
