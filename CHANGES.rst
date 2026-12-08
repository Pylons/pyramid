unreleased
==========

Bug Fixes
---------

- Remove the non-existent ``debug`` option from the
  ``pyramid.authentication.AuthTktCookieHelper`` docstring. Only
  ``AuthTktAuthenticationPolicy`` accepts it, and passing it to the helper
  raised ``TypeError``. See https://github.com/Pylons/pyramid/issues/3681

- Avoid ``inspect.getfullargspec`` when checking view and subscriber
  callables so Python 3.14's deferred annotation evaluation does not resolve
  annotations that Pyramid does not use. See
  https://github.com/Pylons/pyramid/issues/3812

- Correct the ``pop`` declaration on the documentation-only
  ``pyramid.interfaces.IDict``.  It was declared ``pop(k, default=None)``,
  which contradicts its own docstring: with a default always bound, the
  KeyError case it describes cannot arise.  It now reads ``pop(k, *args)``,
  matching ``dict.pop``.  Also correct the ``popitem`` docstring, which
  referred to a key ``k`` that the method does not take.
  See https://github.com/Pylons/pyramid/issues/3237

- Fix a ``TypeError`` that occurred when using
  ``pyramid.authentication.RepozeWho1AuthenticationPolicy`` with debug logging enabled
  and the ``authenticated_userid`` was ``None``.
  See https://github.com/Pylons/pyramid/pull/3814

- Fix an ``AttributeError`` in ``pserve`` when the server is loaded from a
  different config URI than the app, such as when using ``--server``.
  See https://github.com/Pylons/pyramid/pull/3852

2.1 (2026-03-10)
================

- No changes from 2.1rc4.

2.1rc4 (2026-03-10)
===================

- Add static `license` specifier `LicenseRef-Repoze-BSD-derived` to the package
  metadata to satisfy SPDX license format.

2.1rc3 (2026-03-09)
===================

- Add "Operating System :: Independent" trove classifier.

2.1rc2 (2026-03-09)
===================

- Remove static `license` specifier in metadata, relying on the license file instead.

2.1rc1 (2026-03-09)
===================

- Switch dev dependencies to using dependency groups instead of extras.
  See https://github.com/Pylons/pyramid/pull/3810

- Update Github actions to install Python versions using uv instead of setup-python
  to support versions that aren't available by default on hosted runner images.
  See https://github.com/Pylons/pyramid/pull/3810

2.1a1 (2026-02-25)
==================

Features
--------

- Add support for Python 3.12, 3.13, and 3.14.

- Added HTTP 418 error code via `pyramid.httpexceptions.HTTPImATeapot`.
  See https://github.com/Pylons/pyramid/pull/3667

- Base coverage reports in tests on Python 3.14 instead of Python 3.8.

- All scripts now pass a new option ``__script__`` when loading the WSGI app.
  For example, ``pserve`` sets ``__script__ == 'pserve'``. This works for
  ``pserve``, ``pshell``, ``prequest``, ``proutes``, ``ptweens``, ``pviews``,
  as well as when using ``pyramid.paster.bootstrap`` directly.

  When using ``plaster-pastedeploy`` to load an INI file, this option will
  manifest as a new value passed into the ``global_conf`` arg of your
  application factory, where you can use it as part of initializing your app.

  See https://github.com/Pylons/pyramid/pull/3735

- Replace usage of ``md5`` in the Pyramid view system with ``sha256``. This
  is not a security-related feature and is considered an implementation detail
  that should not impact users.

  See https://github.com/Pylons/pyramid/pull/3745

- Replace usage of ``pkg_resources`` in ``pyramid.path.DottedNameResolver``.
  See https://github.com/Pylons/pyramid/pull/3748

- Replace usage of ``pkg_resources`` in ``pdistreport`` and ``pshell`` CLI
  commands. See https://github.com/Pylons/pyramid/pull/3749

- Constrain ``setuptools < 82`` to remain compatible with required ``pkg_resources``
  features.
  Work continues to fully remove ``pkg_resources`` from Pyramid code in future releases.
  See https://github.com/Pylons/pyramid/pull/3795

- Remove internal usages of deprecated ``locale`` and ``datetime`` APIs to reduce
  deprecation warnings.
  See https://github.com/Pylons/pyramid/pull/3808

Bug Fixes
---------

- Fix issues where permissions may be checked on exception views. This is not
  supposed to happen in normal circumstances.

  This also prevents issues where a ``request.url`` fails to be decoded when
  logging info when ``pyramid.debug_authorization`` is enabled.

  See https://github.com/Pylons/pyramid/pull/3741

- Applications raising ``pyramid.exceptions.BadCSRFToken`` and
  ``pyramid.exceptions.BadCSRFOrigin`` were returning invalid HTTP status
  lines with values like ``400 Bad CSRF Origin`` instead of
  ``400 Bad Request``.

  See https://github.com/Pylons/pyramid/pull/3742

- The methods ``LegacySessionCSRFStoragePolicy.check_csrf_token``,
  ``SessionCSRFStoragePolicy.check_csrf_token`` and
  ``CookieCSRFStoragePolicy.check_csrf_token`` now use
  ``errors='backslashreplace'`` when encoding the ``supplied_token`` to
  ``"latin-1"``.
  Previously ``UnicodeEncodeError`` was raised when ``supplied_token``
  could not be encoded to ``"latin-1"``.
  See https://github.com/Pylons/pyramid/pull/3800

Backward Incompatibilities
--------------------------

- Drop support for Python 3.6, 3.7, 3.8, and 3.9.

- Drop support for l*gettext() methods in the i18n module.
  These have been deprecated in Python's gettext module since 3.8, and
  removed in Python 3.11.

- Add `get_spec` method to `IPackageOverrides`.
  See https://github.com/Pylons/pyramid/pull/3792

- When using a cache buster with asset overrides, the cache buster will
  find the first existing file in the override stack, rather than taking the
  first override regardless of whether the file exists or not.
  See https://github.com/Pylons/pyramid/pull/3792

Deprecations
------------

- Deprecated the ability to use a non-existent package with
  ``pyramid.config.Configurator.add_static_view`` and
  ``pyramid.static.static_view``. This can be fixed by choosing a path
  located within a real package as the ``root_dir`` for your static files.
  This is almost always either a misconfig or an attempt to define an alias
  location for use with ``pyramid.config.Configurator.override_asset``.
  See https://github.com/Pylons/pyramid/pull/3752

Documentation Changes
---------------------

- Sync the SQLAlchemy Wiki tutorial with changes to the
  ``pyramid-cookiecutter-starter``. Includes updates to use ``pyproject.toml``
  to replace separate config files for ``pytest``, ``coverage``, and
  ``setuptools``. Also upgrades patterns to support SQLAlchemy 2.0.
  See https://github.com/Pylons/pyramid/pull/3747

- Sync the ZODB Wiki tutorial with changes to the
  ``pyramid-cookiecutter-starter``. Includes updates to use ``pyproject.toml``
  to replace separate config files for ``pytest``, ``coverage``, and
  ``setuptools``.
  See https://github.com/Pylons/pyramid/pull/3751
