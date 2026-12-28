# CheckoutCheck

Catch filenames that can break a teammate's checkout before merging a pull request.
For example, Git can store both **Docs/setup.md** and **docs/setup.md** on Linux.
On a case-insensitive volume those paths can resolve to the same file.

## Run

Requires Python 3.9+ and Git. No dependencies or network access required.

    python checkoutcheck.py /path/to/repo
    python checkoutcheck.py --json /path/to/repo

Omit the path to check the current repository. The tool reads the entire Git index,
including staged changes and excluding untracked files. It never modifies files.

Example output for a repository containing a Windows device name:

    reserved-device: 'docs/aux.txt'
    1 issue(s)

Rename the file with Git, for example with **git mv docs/aux.txt docs/auxiliary.txt**,
on a system that can check it out. Run the check again before committing.

## Automation

Exit codes are 0 for clean, 1 for findings and 2 for errors. JSON output is an
array of objects with code and path. Collisions also include prefix and conflicts_with.
Run on Linux in CI so incompatible paths can be checked out before scanning.

## Coverage

Checks common Windows device names, forbidden characters, trailing dots or spaces,
and collisions between file or directory names after Unicode case folding and NFC
normalization. These rules are conservative approximations. Actual filesystem rules
vary. Path length, symlink targets and submodule contents are outside scope.
Git filenames must be UTF-8.

## Contributing

Run **python -m unittest -v**. Please include a minimal filename example and a
regression test with each new rule. Report the OS and filesystem when possible.

MIT licensed.
