#!/usr/bin/env python3
"""Does every quiz page actually WORK? Run it before you ship.

check.py checks how a quiz looks and reads. This checks that it runs.
It opens every quiz page (lesson-N-quiz.html and final-exam.html) in a real
headless browser, the way a student would, and fails if:

  - the page throws a script error
  - clicking an answer does not select it
  - unlocking with every answer wrong does not keep it locked
  - unlocking with every answer right does not reveal the reward
  - the revealed rule or prompt box is empty

    python3 check_works.py              check every page
    python3 check_works.py final-exam   check one

Needs Playwright:  pip install playwright && python3 -m playwright install chromium
Exit code 1 if any page is broken.
"""
import glob, os, re, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))

ANSWER_ALL = """(right) => {
  const qs = [...document.querySelectorAll('[data-correct]')];
  qs.forEach(q => {
    const opts = [...q.querySelectorAll('.opt')];
    const pick = right ? opts.find(o => o.dataset.opt === q.dataset.correct)
                       : opts.find(o => o.dataset.opt !== q.dataset.correct);
    pick.click();
  });
  return qs.length;
}"""

def check(page, path):
    bad, errors = [], []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto("file://" + path)
    page.wait_for_timeout(300)

    if page.locator("[data-correct]").count() == 0:
        return ["no questions found on the page"]

    # Any "all five" / "all 27" the page says must match the real question count.
    # Catches text copied from another quiz (the Final Exam once said "five").
    count = page.locator("[data-correct]").count()
    words = {"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,
             "eight":8,"nine":9,"ten":10}
    page.locator("#unlock").click()          # nothing answered yet
    page.wait_for_timeout(150)
    text = page.inner_text("body")
    for said in re.findall(r"\b[Aa]ll (\w+) (?:questions|to unlock)", text):
        n = words.get(said.lower(), int(said) if said.isdigit() else None)
        if n is not None and n != count:
            bad.append(f"page says 'all {said}' but has {count} questions")
    page.goto("file://" + path)               # reset before the real test
    page.wait_for_timeout(300)

    first = page.locator(".opt").first
    first.click()
    if first.get_attribute("aria-pressed") != "true":
        bad.append("clicking an answer does not select it")

    page.evaluate(ANSWER_ALL, False)
    page.locator("#unlock").click()
    page.wait_for_timeout(200)
    if "Unlocked" in page.inner_text("#result"):
        bad.append("all-wrong answers still unlocked the reward")

    page.evaluate(ANSWER_ALL, True)
    page.locator("#unlock").click()
    page.wait_for_timeout(300)
    if "Unlocked" not in page.inner_text("#result"):
        bad.append("all-correct answers did not unlock the reward")
    else:
        for box in ("#rule", "#prompt"):
            if page.locator(box).count() and not page.locator(box).inner_text().strip():
                bad.append(f"revealed {box} box is empty")

    return [f"script error: {e}" for e in errors] + bad

def main():
    pages = sorted(glob.glob(os.path.join(HERE, "lesson-*-quiz.html"))) + \
            sorted(glob.glob(os.path.join(HERE, "final-exam.html")))
    if len(sys.argv) > 1:
        pages = [p for p in pages if sys.argv[1] in os.path.basename(p)]
    fails = 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for path in pages:
            page = browser.new_page()
            bad = check(page, path)
            page.close()
            name = os.path.basename(path)
            if bad:
                fails += 1
                print(f"  FAIL  {name}")
                for b in bad: print(f"      {b}")
            else:
                print(f"  ok    {name}")
        browser.close()
    print()
    if fails:
        print(f"{fails} page(s) are broken for students. Fix before shipping.")
        sys.exit(1)
    print("Every quiz page works.")

if __name__ == "__main__":
    main()
