#!/usr/bin/env python3
"""Walk the LIVE course on vqsuccess.com the way a student does, and fail
if anything a student needs is broken.

The lesson pages live in GoHighLevel, not in this repo, so they can break
without anyone touching this repo. This runs every day on GitHub and emails
the repo owner if it fails.

Starting at each course home page it follows the "Click Here to Start ..."
button from page to page until the end, and on every page checks:

  - the page loads
  - every quiz it embeds loads, and a lesson-N page embeds lesson-N-quiz
  - every "Download the ..." link gives a real file a stranger can open
    (not a Google sign-in page, which is what an unshared or deleted file gives)
  - the "Click Here" button leads somewhere that loads

    python3 check_live_course.py

When a new course level goes live, add its home page to COURSES.
Exit code 1 if anything is broken.
"""
import html, re, sys, urllib.request

COURSES = [
    "https://vqsuccess.com/ai-copywriting/level-beginners",
    # "https://vqsuccess.com/ai-copywriting/level-intermediate",  # add when live
]
UA = {"User-Agent": "Mozilla/5.0 (course link check)"}
MAX_PAGES = 60

def fetch(url, first_bytes=None):
    req = urllib.request.Request(url, headers=dict(UA, **({"Range": f"bytes=0-{first_bytes}"} if first_bytes else {})))
    try:
        r = urllib.request.urlopen(req, timeout=45)
        return r.status, r.geturl(), r.read()
    except urllib.error.HTTPError as e:
        return e.code, url, b""
    except Exception as e:
        return 0, url, str(e).encode()

def clean(raw):
    # GoHighLevel stores page content escaped inside JSON; undo that.
    t = raw.decode("utf-8", "replace")
    t = t.replace("\\u002F", "/").replace("\\u003C", "<").replace("\\u003E", ">").replace('\\"', '"')
    return html.unescape(t)

def check_download(label, file_id):
    st, final, body = fetch(f"https://drive.google.com/uc?export=download&id={file_id}", first_bytes=1023)
    if st not in (200, 206):
        return f"{label}: Drive returned {st}"
    if "accounts.google.com" in final or body[:15].lower().startswith((b"<!doctype", b"<html")):
        return f"{label}: not downloadable by students (file unshared, deleted or moved). Drive id {file_id}"
    return None

def check_course(home):
    problems, seen, url = [], set(), home
    while url and url not in seen and len(seen) < MAX_PAGES:
        seen.add(url)
        name = url.replace(home, "") or "/ (course home)"
        st, _, raw = fetch(url)
        if st != 200:
            problems.append(f"{name}: page returned {st}")
            break
        page = clean(raw)

        m = re.search(r"/lesson-(\d+)$", url)
        quizzes = sorted(set(re.findall(r"https://sethczerepak\.github\.io/aic-course/[\w-]+\.html", page)))
        for q in quizzes:
            qs, _, _ = fetch(q)
            if qs != 200:
                problems.append(f"{name}: quiz {q.rsplit('/',1)[-1]} returned {qs}")
        if m:
            want = f"lesson-{m.group(1)}-quiz.html"
            if not any(q.endswith(want) for q in quizzes):
                problems.append(f"{name}: does not embed {want} (found: {[q.rsplit('/',1)[-1] for q in quizzes] or 'no quiz'})")

        for file_id, label in dict.fromkeys(re.findall(
                r"export=download&(?:amp;)?id=([\w-]+)['\"][^>]*>\s*(Download the [^<\\]+)", page)):
            p = check_download(label.strip(), file_id)
            if p: problems.append(f"{name}: {p}")

        target = None
        for href, text in re.findall(r"<a[^>]+href=['\"]([^'\"]+)['\"][^>]*>(.*?)</a>", page, re.S):
            if re.search(r"Click Here to (?:Start|Take)", re.sub(r"<[^>]+>", "", text)):
                target = href
                break
        if target and "github.io" in target:          # the final exam: last stop
            ts, _, _ = fetch(target)
            if ts != 200: problems.append(f"{name}: button target {target} returned {ts}")
            target = None
        if target and target.startswith("/"):
            target = "https://vqsuccess.com" + target
        url = target
        print(f"  checked {name}  quizzes={len(quizzes)}")
    if len(seen) < 3:
        problems.append(f"only reached {len(seen)} page(s) from {home}: the 'Click Here' chain looks broken")
    return problems, len(seen)

def main():
    total_bad = 0
    for home in COURSES:
        print(home)
        problems, n = check_course(home)
        for p in problems: print(f"  FAIL  {p}")
        print(f"  {n} pages walked, {len(problems)} problem(s)\n")
        total_bad += len(problems)
    if total_bad:
        print(f"{total_bad} problem(s) a student would hit. Fix them.")
        sys.exit(1)
    print("The live course works end to end.")

if __name__ == "__main__":
    main()
