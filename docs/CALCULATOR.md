# Desmos during questions

Select **Desmos calculator** while solving a practice or active assessment
question. It is available in adaptive practice, topic/mixed tests, diagnostics,
SAT simulations and fixed research assessments. The question and answers stay
in MathMind while the official hosted calculator opens in a separate panel.

## Controls

- Desktop: use the grip to drag the panel, or focus **Move calculator** and
  press an arrow key. Movement stays within the viewport. Expand/restore changes
  the available space; **Close calculator** returns to the question.
- Mobile: the calculator uses a screen-sized dialog with a visible close control.
  Background question controls are inactive until it closes, and keyboard focus
  stays within the dialog. Use Desmos's expression-list arrows to switch between
  entering expressions and viewing the graph on a narrow screen. Desmos provides
  its own expression keypad; the new-tab link is also available.
- Hiding/reopening the panel keeps the same live calculator frame and expressions.
  Work also stays available across questions in that practice/test view. Leaving
  the view or signing out unmounts the frame; MathMind does not save expressions
  to a student record or restore them after a page reload.
- **Reload** starts a new frame and may clear unsaved expressions. The always
  available **Open Desmos in new tab** link provides access if embedding, the
  school network or browser settings prevent the frame from loading.
- The test timer continues while the calculator is open. Opening, moving and
  closing it do not submit an answer, change the selected option, pause a module
  or change the server deadline. Keyboard Escape closes MathMind's panel when
  focus is in its controls; Desmos handles keyboard events inside its own frame.

## Official calculator and integration boundary

The frame loads
<https://www.desmos.com/testing/collegeboard/graphing>, the College Board
assessment configuration linked from [Desmos Testing](https://www.desmos.com/testing).
Desmos explains why exam-specific configurations can differ from its standard
calculator in [Practice With Testing Calculators](https://help.desmos.com/hc/en-us/articles/18228147914381-Practice-With-Testing-Calculators).
The implementation uses the hosted calculator rather than copying its code or
embedding an API key. MathMind is an independent practice platform; this feature
does not make it Bluebook or imply College Board/Desmos endorsement.

The third-party page loads only after the learner opens the calculator. Its URL
is fixed, with `referrerPolicy="no-referrer"`; MathMind sends no question text,
student ID, account token, answer or research record to the frame. Cross-origin
isolation and a sandbox separate it from the application. Internet access and
availability of the external Desmos service are required. Desmos's own page and
privacy terms apply to information a learner enters directly there.

## Research and preserved behaviour

Question text/keys, fixed form versions, the bank, BKT equations and prior
research results are unchanged. Calculator access is part of this platform
release; future participant protocols should record tool availability when
interpreting assessments. Existing empirical/synthetic findings were not rerun
or reinterpreted as effects of calculator access.
