from pathlib import Path
from subprocess import check_output
import sys


def main(owner: str) -> None:
    login = check_output(["gh", "api", "user", "--jq", ".login"], text=True).strip()
    if login.lower() != owner.lower():
        raise SystemExit("Repository counts must use credentials for the profile owner.")

    visibilities = check_output(
        [
            "gh", "api", "--paginate", "user/repos?affiliation=owner&per_page=100",
            "--jq", ".[].visibility",
        ],
        text=True,
    ).splitlines()
    if not visibilities or set(visibilities) - {"public", "private"}:
        raise SystemExit("GitHub did not return a valid list of owned repositories.")

    public = visibilities.count("public")
    private = visibilities.count("private")
    counts = f"""<table align="center">
  <tr>
    <th align="center" width="100">Public repos</th>
    <th align="center" width="100">Private repos</th>
    <th align="center" width="100">Total repos</th>
  </tr>
  <tr>
    <td align="center"><strong>{public}</strong></td>
    <td align="center"><strong>{private}</strong></td>
    <td align="center"><strong>{public + private}</strong></td>
  </tr>
</table>"""

    readme = Path(__file__).resolve().parent.parent / "README.md"
    original = readme.read_text(encoding="utf-8")
    start = "<!-- repository-counts:start -->\n"
    end = "\n<!-- repository-counts:end -->"
    if original.count(start) != 1 or original.count(end) != 1:
        raise SystemExit("Expected one repository counts block in README.md.")
    before, _, block = original.partition(start)
    previous_counts, separator, after = block.partition(end)
    if not separator:
        raise SystemExit("The repository counts markers are out of order.")
    if previous_counts != counts:
        readme.write_text(before + start + counts + end + after, encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
