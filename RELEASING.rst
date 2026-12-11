Releasing Pyramid
=================

- For clarity, we define releases as follows.

  - Alpha, beta, dev and similar statuses do not qualify whether a release is major or minor.
    The term "pre-release" means alpha, beta, or dev.

  - A release is final when it is no longer pre-release.

  - A *major* release is where the first number either before or after the first dot increases.
    Examples: 1.6 to 1.7a1, or 1.8 to 2.0.

  - A *minor* or *bug fix* release is where the number after the second dot increases.
    Example: 1.6 to 1.6.1.

Prepare new major release
-------------------------

- Until the final release, "main" and the release branch stay in sync: make release changes on "main" and merge "main" into the release branch.
  This keeps backporting to a minimum before the release.
  The only commits made directly on the release branch are the branch-specific references below.

- Create docs/whatsnew-X.Y.rst for the new release and add it to the toctree in docs/index.rst.
  The whatsnew document must exist on "main" as well as the release branch.
  Commit it on "main" before creating the release branch.
  If it was created on the release branch instead, backport it to "main" right away.

- Create the release branch from "main", named ``X.Y-branch``.

- For each ``pyramid-cookiecutter-*``, make a new branch off "main" with the same name to align with the new Pyramid release branch name.
  On the new branch, set ``OVERRIDE_PYRAMID`` in .github/workflows/ci-tests.yml to Pyramid's release branch, for example ``git+https://github.com/Pylons/pyramid@X.Y-branch``.
  Every cookiecutter branch except "latest" tests against the Pyramid git branch of the same name, and keeps doing so after the release, so its CI covers fixes before they are released.

- On the release branch only, make the branch-specific changes.
  When you merge "main" into the release branch later, keep the release branch's version of these:

  - In the docs, update the ``cookiecutter`` command with the new branch name, for example, ``cookiecutter gh:Pylons/pyramid-cookiecutter-starter --checkout x.y-branch``.
    A search for ``cookiecutter gh:Pylons/pyramid-cookiecutter-`` should return all instances to be updated.

  - Update README.rst to use correct versions of badges, URLs, and ALT option according to the new release branch name.

  - Change the [project.urls] in pyproject.toml to reference the release branch.

  - In docs/conf.py, update values under html_theme_options for in_progress and outdated across main, releasing branch, and previously released branch.
    Also in the previously released branch only, uncomment the sections to enable pylons_sphinx_latesturl.

Make a major release (including pre-releases)
---------------------------------------------

- Do the release prep on "main"::

  $ git checkout main
  $ git pull

- Do platform test via tox::

  $ tox -r

  Make sure statement coverage is at 100% (the test run will fail if not).

- Run tests on Windows if feasible.

- Ensure all features of the release are documented (audit CHANGES.rst or communicate with contributors).

- Change CHANGES.rst heading to reflect the new version number.

- Copy relevant changes (delta bug fixes) from CHANGES.rst to docs/whatsnew-X.X.

- Update whatsnew-X.X.rst in docs to point at change log entries for individual releases if applicable.

- In contributing.md, update branch descriptions.

- Change the version in pyproject.toml to the release version number.

- Make sure the package builds and the PyPI long description renders::

  $ tox -e build

- Commit these changes as ``prep X.X`` and push to "main".

- Merge "main" into the release branch, keeping the branch-specific references listed above, and push.
  Wait for CI to pass on that push::

  $ git checkout X.Y-branch
  $ git pull
  $ git merge main
  $ git push origin X.Y-branch

- Manually run the cookiecutter workflow on the matching cookiecutter branch and wait for it to pass.
  It installs Pyramid from the release branch, so it tests the generated project against what is about to be released::

  $ gh workflow run ci-tests.yml --repo Pylons/pyramid-cookiecutter-starter --ref X.Y-branch

  Or run "Build and test" from the cookiecutter's Actions tab and select ``X.Y-branch``.

- Tag the tip of the release branch (the merge commit), not the ``prep X.X`` commit on "main".
  The commit on "main" would also pass the publish checks, but it would publish main's README badges and cookiecutter references.
  The tag must match the version in pyproject.toml exactly, for example ``2.1``::

  $ git tag -s X.X -m X.X
  $ git push origin X.X

- Pushing the tag runs the Publish workflow (.github/workflows/publish.yml), which:

  - refuses to publish unless ci-tests passed on a push of the tagged commit to main or a release branch (re-run the workflow once it has),

  - builds the sdist and wheel and fails if the tag does not match the version in their metadata,

  - uploads them to PyPI via trusted publishing from the ``publish`` GitHub environment,

  - creates a GitHub release for the tag with the files attached, linking to the Changelog URL in [project.urls].

- Check the release on https://pypi.org/project/pyramid/ and the GitHub releases page.

- First release only: the ``publish`` GitHub environment must exist and only allow tags matching ``[0-9]*``, and PyPI must list this repository's ``publish.yml`` workflow and ``publish`` environment as a trusted publisher.

- Configure RTD to publish the new release version of the docs.

- After the final release, "main" and the release branch stop syncing.
  Follow "Prepare main for further development" below.

Make a bug fix release (X.Y.Z, after the final release)
-------------------------------------------------------

- Release branches are no longer merged from "main".
  Land each fix on "main" and backport it to the release branch.

- The release branch must contain .github/workflows/publish.yml.
  Backport it first if the branch was created before the workflow existed.

- On the release branch, do platform test via tox (``tox -r``) and run tests on Windows if feasible.

- Change CHANGES.rst heading to reflect the new version number.

- In docs/whatsnew-X.X.rst, add a link under "Bug Fix Releases" to the changes in CHANGES.rst.
  Backport this change to "main" so its copy of the whatsnew document stays current.

- Change the version to the release version number (in pyproject.toml, or in setup.py on branches that still keep it there, such as 2.0-branch).

- Make sure the package builds and the PyPI long description renders::

  $ tox -e build

- Commit these changes as ``prep X.Y.Z`` and push to the release branch.
  Wait for CI to pass on that push.

- Manually run the cookiecutter workflow on the matching cookiecutter branch and wait for it to pass, as for a major release::

  $ gh workflow run ci-tests.yml --repo Pylons/pyramid-cookiecutter-starter --ref X.Y-branch

- Tag the prep commit and push the tag, which runs the Publish workflow as described above::

  $ git tag -s X.Y.Z -m X.Y.Z
  $ git push origin X.Y.Z

- Check the release on https://pypi.org/project/pyramid/ and the GitHub releases page.

Prepare "main" for further development (major releases only)
------------------------------------------------------------

- Checkout "main".

- In CHANGES.rst, preserve headings but clear out content.
  Add heading "unreleased" for the version number.

- From the release branch, forward port the changes in CHANGES.rst to HISTORY.rst.

- In contributing.md, forward port branch descriptions from release branch.

- In docs/conf.py, add a commented line under pylons_sphinx_latesturl_pagename_overrides for the release.

- Add ``:ignore-missing-references:`` as the first line of docs/whatsnew-X.Y.rst for the release.
  The page is now a historical record, and APIs it references may later be removed or renamed.
  The field keeps those references from warning in nitpicky builds while they still render as code.

- Change the version in pyproject.toml to the next version number.

- Change the [project.urls] to reference the correct branch/version.

- Update README.rst to use correct versions of badges, URLs, and ALT option for "main" instead of the major release version.

- In the docs, update the ``cookiecutter`` command with ``main``, for example, ``cookiecutter gh:Pylons/pyramid-cookiecutter-starter --checkout main``.
  A search for ``cookiecutter gh:Pylons/pyramid-cookiecutter-`` should return all instances to be updated.

Update previous version (final releases only)
---------------------------------------------

- In docs/conf.py, update values under html_theme_options for in_progress and outdated.
  Uncomment the sections to enable pylons_sphinx_latesturl.

- Configure RTD to point the "latest" alias to the new release version of the docs.

Cookiecutters
-------------

- For each cookiecutter, clone the newly released branch to "latest" branch.
  On "latest" only, set ``OVERRIDE_PYRAMID`` in .github/workflows/ci-tests.yml to ``""`` so it tests against the latest Pyramid release on PyPI, which is what users of "latest" get.

Marketing and communications
----------------------------

- Edit Pylons/trypyramid.com/layouts/page/documentation.html for major releases, pre-releases, and once pre-releases are final.

- Edit `https://wiki.python.org/moin/WebFrameworks <https://wiki.python.org/moin/WebFrameworks>`_.

- Edit `https://en.wikipedia.org/wiki/Pylons_project <https://en.wikipedia.org/wiki/Pylons_project>`_.

- Edit `https://www.wikidata.org/wiki/Q2342759 <https://www.wikidata.org/wiki/Q2342759>`_.
  Under "software identifier version", click "add value", and enter the current release version.
  Click "add qualifier", select "publication date" from auto-complete, and enter the publication date.
  Click "add reference", and add references for "publication date", "reference URL" (the most recent tag on GitHub), "retrieved" as the publication date, and "title" specifying "Release #.#.#" and select the language.
  Click "publish".
  The data on this page gets pulled in to `https://en.wikipedia.org/wiki/Comparison_of_server-side_web_frameworks#Python <https://en.wikipedia.org/wiki/Comparison_of_server-side_web_frameworks#Python>`_.

- Announce to Twitter using the tweet template below.

- Announce to maillist using the email template below.

Announcement templates
----------------------

Tweet::

  Pyramid 2.x released.

  PyPI
  https://pypi.org/project/pyramid/2.x/

  === One time only for new version, first pre-release ===
  What's New
  https://docs.pylonsproject.org/projects/pyramid/en/2.X-branch/whatsnew-2.X.html
  === For all subsequent pre-releases ===
  Changes
  https://docs.pylonsproject.org/projects/pyramid/en/2.X-branch/changes.html#version-yyyy-mm-dd

  Issues
  https://github.com/Pylons/pyramid/issues

Email::

  Pyramid 2.X.X has been released.

  The full changelog is here:
  https://docs.pylonsproject.org/projects/pyramid/en/2.X-branch/changes.html

  What's New In Pyramid 2.X:
  https://docs.pylonsproject.org/projects/pyramid/en/2.X-branch/whatsnew-2.X.html

  2.X release documentation (across all alphas and betas, as well as when it gets
  to final release):
  https://docs.pylonsproject.org/projects/pyramid/en/2.X-branch/

  You can install it via PyPI:

    pip install Pyramid==2.X

  Enjoy, and please report any issues you find to the issue tracker at
  https://github.com/Pylons/pyramid/issues

  Thanks!

  - Pyramid core developers
