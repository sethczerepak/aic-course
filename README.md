# AI Copywriting course quizzes

Every quiz page for the AI Copywriting beginner course lives here and is served
from GitHub Pages at https://sethczerepak.github.io/aic-course/lesson-N-quiz.html

## Before you ship a quiz, run this

    python3 check.py

It reads **Lessons 1, 2 and 3** and holds every other quiz to what they do:
the title, the heading, the unlock button, the copy button, both miss headings,
the rewatch link, the footer, the reveal heading, the question count and the
resize script.

It does not describe the pattern from memory or from a document. It reads the
published work, so it cannot drift away from it. If Lessons 1-3 ever disagree
with each other, it stops and says so instead of guessing.

Exit code 1 means something deviates. Fix it before shipping.

## And this: does it actually work?

    python3 check_works.py

`check.py` checks how a quiz looks. `check_works.py` checks that it runs. It
opens every page, including `final-exam.html`, in a real headless browser and
fails if the page throws a script error, if clicking an answer does not select
it, if wrong answers unlock, or if right answers do not unlock the reward.

Both checks also run automatically on every push (`.github/workflows/`). If a
run fails, GitHub emails you. A red X on the commit means students are looking
at a broken page: fix it before anything else.

## And the live course, every day

    python3 check_live_course.py

The lesson pages live in GoHighLevel, not here, so they can break without this
repo changing: a download unshared in Drive, a quiz embed removed, a "Click
Here" button pointing at the wrong page. This walks the live course the way a
student does, from the course home through every lesson to the Final Exam, and
fails if any page, quiz, download or button is broken. It runs on GitHub every
morning and emails you if it fails. When a new course level goes live, add its
home page to `COURSES` at the top of the file.

One rule that would have prevented the Final Exam bug: never paste multi-line
text straight inside a `"..."` JavaScript string. A line break inside quotes
breaks the whole script, and the page looks fine but nothing clicks.

    var rule = "line one\nline two";     // fine: \n escapes
    var rule = `line one
    line two`;                            // fine: backticks
    var rule = "line one
    line two";                            // BROKEN

## Building a new quiz

Copy the nearest existing quiz, swap the content, then run `check.py` until it
passes. Do not invent new wording for buttons or headings. If you think the
pattern itself should change, change Lessons 1-3 first and deliberately, so the
reference moves on purpose rather than by accident.

## Why this file exists

Lesson 4 renamed its quiz from "The Lesson 4 Quiz" to "The Concrete & Specific
Quiz". Lessons 5, 6 and 7 were each built by copying the one before, so they
inherited it. Lesson 7 also renamed its unlock button and dropped the VQ logo
from its footer. None of it was caught until Seth spotted it himself, weeks
later. That is what this check is for.

In December 2026 the Final Exam shipped with a line break inside a JavaScript
string. The questions displayed but no answer could be clicked, for every
student, until one of them reported it on YouTube. `check.py` did not catch it
because it never runs the page and never looked at the Final Exam.
`check_works.py` and the automatic run on every push are what close that gap.
