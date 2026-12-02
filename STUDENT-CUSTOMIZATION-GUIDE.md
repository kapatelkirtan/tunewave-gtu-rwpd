# Student Customization Guide

This file identifies work that you should personally complete before claiming the student-customized part of the project.

## Important honesty note

The comments mark an AI-assisted scaffold and student-editable code. They do not establish that the student already authored 40% of the delivered source. Authorship must reflect the edits you really make. Do not tell the teacher that you personally wrote the starter code before you have edited it.

## Recommended student work

1. Open `student-customization.js`.
2. Change `headingFirstLine` and `headingSecondLine` to wording you understand and want to present.
3. Personalise at least 5 items in `quickSearches`. Each item has:
   - `label`: text shown on the button
   - `query`: search text sent to TuneWave
   - `style`: optional CSS colour class
4. Update `footerCredit` only if your project group requires a different credit.
5. Open `style.css` and edit the three marked colour variables: `--acid`, `--cyan`, and `--orange`. Preview and describe the visible result.
6. Record what you changed, why you changed it, and the before/after appearance.

## How to explain the customisation script

- `window.TUNEWAVE_STUDENT_CUSTOMIZATION` stores the values in one JavaScript object.
- `document.querySelector()` finds an existing HTML element.
- `replaceChildren()` replaces an element's content.
- `createElement()` creates a new HTML element.
- `dataset.query` creates the `data-query` attribute used by the existing search click handler.
- `textContent` inserts text safely without treating it as HTML.
- `forEach()` repeats the button-creation steps for every search topic.

## Suggested 60/40 classroom tracking

| Area | Starting attribution | Student action |
|---|---|---|
| Bootstrap grid and base structure | AI-assisted scaffold | Read and explain it |
| Existing TuneWave player/provider logic | Preserved project code | Demonstrate and explain it |
| Student heading and quick-search topics | Student-customizable | Personally edit values |
| Accent colours | Student-customizable | Personally choose and test values |
| Final contribution percentage | Not measured automatically | Agree the counting method with the teacher |

There is no universal standard for calculating a percentage split by lines of code, features, or effort. Ask your teacher which method is expected. The safest evidence is your genuine edits, notes, and ability to explain them.
