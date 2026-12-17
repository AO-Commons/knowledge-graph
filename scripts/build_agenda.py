#!/usr/bin/env python3
"""Write the research agenda, joined to the corpus, as a file anyone can read.

    python3 scripts/build_agenda.py                 # site/agenda.json
    python3 scripts/build_agenda.py --out path.json

`data/agenda.yml` says what AO Commons thinks needs answering and which of
the corpus's questions each problem meets. This fills in what the corpus
holds for each: the claims that ask the question, the claims bearing on its
answer, and how much of each stream's reading list has been read. The website
reads the published copy when it builds /research, so no count on that page
is typed in by hand.

Built by the Pages workflow and published beside the site, not committed:
every reading changes the counts, and a committed copy would either go stale
or fail every pull request that adds a claim. The inputs are committed; the
output is rebuilt from them.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))

from ao_commons_kg.agenda import load_and_build  # noqa: E402

OUTPUT = REPO / "site" / "agenda.json"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=OUTPUT)
    args = parser.parse_args(argv)

    data = load_and_build()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=False) + "\n",
                        encoding="utf-8")
    c = data["counts"]
    print(f"wrote {args.out}  {args.out.stat().st_size:,} bytes")
    print(f"  {c['streams']} streams · {c['problems']} problems, "
          f"{c['problems_with_a_question']} meeting a question in the corpus · "
          f"{c['questions_on_the_agenda']} of {c['questions']} questions on the agenda")
    for stream in data["streams"]:
        cov = stream["coverage"]
        print(f"  {stream['name'][:38]:38s} {cov['problems_with_a_question']:>2}/{cov['problems']} problems "
              f"· reading list {cov['reading_list_read']}/{cov['reading_list_held']} read "
              f"· {cov['claims_from_reading_list']} claims")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
