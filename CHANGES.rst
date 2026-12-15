unreleased
==========

Features
--------

- Add a ``pyramid_default`` argument to ``pyramid.renderers.JSON`` (and thus
  ``JSONP``, ``json_renderer_factory`` and ``jsonp_renderer_factory``).  It
  defaults to ``True``, preserving the existing behavior.  When set to
  ``False`` the renderer invokes the configured serializer without passing
  Pyramid's ``default`` callback, allowing an existing serializer -- such as a
  ``json.JSONEncoder`` subclass -- to keep its own ``default`` method.  Note
  that ``__json__`` support and adapters registered via ``add_adapter`` are
  disabled for that renderer.
  See https://github.com/Pylons/pyramid/issues/3825

- Remove ``setuptools`` as a dependency.
  See https://github.com/Pylons/pyramid/pull/3847

- Add ``Configurator.resolve_asset`` and ``Request.resolve_asset`` methods.
  See https://github.com/Pylons/pyramid/pull/3815

- Add asset specification support to ``pyramid.response.FileResponse``.
  See https://github.com/Pylons/pyramid/pull/3836

- Add support for Python 3.15.
  See https://github.com/Pylons/pyramid/pull/3840

- Add exceptions raised at runtime when an application uses a feature it never
  configured.  Each subclasses ``pyramid.exceptions.ConfigurationError`` and
  also inherits the exception raised there before, so existing ``except``
  clauses keep working:

  - ``MissingSessionFactoryError`` (an ``AttributeError``) from
    ``request.session`` and the default CSRF storage policy when no session
    factory is registered.

  - ``MissingRouteError`` (a ``KeyError``) when generating a URL for an
    unknown route name, available as ``route_name``.

  - ``MissingStaticViewError`` (a ``ValueError``) when generating a static URL
    that no static view serves.  The requested path is available as
    ``path``.

  - ``MissingRendererFactoryError`` (a ``ValueError``) when no renderer factory
    is registered for a renderer name or extension, available as
    ``renderer_type``.

  See https://github.com/Pylons/pyramid/issues/3627

- Speed up configuration conflict resolution during ``config.commit()`` and
  ``config.make_wsgi_app()``. Actions are no longer removed from the pending
  list one at a time, which was quadratic in the number of actions and slowed
  startup noticeably for applications with thousands of routes and views.
  Thanks to Russell Ballestrini for the original patch.
  See https://github.com/Pylons/pyramid/pull/3850

- Route patterns are now normalized by ``config.add_route`` to begin with
  exactly one leading slash, so the pattern reported by ``IRoute.pattern``,
  introspection, and ``proutes`` is always absolute from the application root.
  See Backward Incompatibilities for details.
  See https://github.com/Pylons/pyramid/pull/3851

- The ``route_prefix`` argument of the ``Configurator`` constructor,
  ``config.include``, and ``config.route_prefix_context`` is now normalized
  consistently to begin with exactly one leading slash, keeping a trailing
  slash if supplied. This makes ``inherit_slash=True`` work with a
  ``route_prefix`` as documented. See Backward Incompatibilities for details.
  See https://github.com/Pylons/pyramid/pull/3853

- URLs generated for a route whose pattern has a ``*stararg`` immediately
  preceded by a slash, such as ``/foo/*traverse``, no longer contain a
  duplicated slash when the remainder starts with a slash.
  ``request.route_url('foo', traverse='/a/b')`` now generates ``/foo/a/b``
  instead of ``/foo//a/b``, and ``request.resource_url(resource,
  route_name='foo')`` generates ``/foo/a/b/`` instead of ``/foo//a/b/``. A
  route pattern of ``/*traverse`` no longer generates a scheme-relative
  ``//a/b``. One leading slash is now dropped from the remainder of such
  routes, whether it is passed as a string or as a tuple starting with an
  empty segment. Patterns such as ``/foo*traverse``, whose stararg is not
  preceded by a slash, are unchanged.
  See https://github.com/Pylons/pyramid/issues/1278

Bug Fixes
---------

- ``pyramid.csrf.check_csrf_origin`` now fails the check (raising
  ``BadCSRFOrigin``, or returning ``False`` with ``raises=False``) when the
  ``Origin`` or ``Referer`` header is not a parseable URL, such as
  ``https://[::1``. Previously ``urllib.parse.urlparse`` raised ``ValueError``
  and the request failed with a 500 error instead of a 400.

- ``pyramid.authentication.parse_ticket`` now raises ``BadTicket`` instead of
  ``TypeError`` when the digest of an ``auth_tkt`` cookie contains non-ASCII
  characters. Such a cookie made ``AuthTktCookieHelper.identify`` fail with an
  unhandled exception (and the request with a 500 error) instead of treating
  the request as unauthenticated.
  See https://github.com/Pylons/pyramid/pull/3884

- Remove the non-existent ``debug`` option from the
  ``pyramid.authentication.AuthTktCookieHelper`` docstring. Only
  ``AuthTktAuthenticationPolicy`` accepts it, and passing it to the helper
  raised ``TypeError``. See https://github.com/Pylons/pyramid/issues/3681

- The deprecated ACL-related aliases in ``pyramid.security`` (``Everyone``,
  ``Authenticated``, ``Allow``, ``Deny``, ``ALL_PERMISSIONS``, ``DENY_ALL``,
  ``AllPermissionsList``, ``ACLAllowed`` and ``ACLDenied``) are now the same
  objects as their ``pyramid.authorization`` counterparts.  Previously
  ``pyramid.security.ALL_PERMISSIONS`` and
  ``pyramid.security.DENY_ALL`` did not compare equal to the
  ``pyramid.authorization`` versions, and the ACL classes were distinct
  base classes.  The implementations now live in ``pyramid.authorization``
  and the aliases still emit a ``DeprecationWarning``.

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

- The ``pserve``, ``prequest``, ``proutes``, ``pshell``, ``ptweens`` and
  ``pviews`` scripts now print an error message and exit with status ``1``,
  instead of printing a traceback, when the config file does not exist or the
  config URI cannot be loaded by ``plaster``.
  See https://github.com/Pylons/pyramid/pull/3766

- Fix an ``AttributeError`` in ``pserve`` when the server is loaded from a
  different config URI than the app, such as when using ``--server``.
  See https://github.com/Pylons/pyramid/pull/3766

- Fix ``config.route_prefix_context`` and ``config.include`` removing a
  trailing slash from the ``route_prefix``, which prevented it from being
  inherited by routes added with ``config.add_route(..., inherit_slash=True)``
  as documented. For example, a route added with
  ``config.add_route('users', '', inherit_slash=True)`` within
  ``config.route_prefix_context('/users/')`` now has the pattern ``/users/``
  and matches ``/users/`` instead of ``/users``.
  See https://github.com/Pylons/pyramid/issues/3758

Backward Incompatibilities
--------------------------

- Route patterns are now normalized by ``config.add_route`` to begin with
  exactly one leading slash, such that patterns are always absolute from the
  application root. For example, ``config.add_route('idea', 'ideas/{idea}')``
  now reports a pattern of ``/ideas/{idea}`` via ``IRoute.pattern``,
  introspection, and ``proutes``, and an empty pattern is reported as ``/``.
  A leading slash was already implied when matching, so matching and URL
  generation are unchanged. Code that inspects route patterns and expects them
  to match exactly what was passed to ``config.add_route`` may need to be
  updated.
  See https://github.com/Pylons/pyramid/pull/3851

- The ``route_prefix`` argument of the ``Configurator`` constructor,
  ``config.include``, and ``config.route_prefix_context`` is now normalized
  consistently. The resulting ``config.route_prefix`` begins with exactly one
  leading slash, and a trailing slash, if supplied, is kept (repeated trailing
  slashes are collapsed into one). For example, ``'users/'`` becomes
  ``'/users/'``.

  Previously, ``config.include`` and ``config.route_prefix_context`` removed
  both the leading and trailing slashes. Keeping the trailing slash fixes
  ``inherit_slash`` (see Bug Fixes), but routes added with
  ``inherit_slash=True`` under a ``route_prefix`` with a trailing slash now
  match only with the trailing slash. Routes added without ``inherit_slash``
  are unaffected. A ``route_prefix`` of ``'/'`` passed to either adds a
  trailing slash to the current prefix, while an empty or ``None``
  ``route_prefix`` leaves it unchanged. Code that reads
  ``config.route_prefix`` and expects it not to start with a slash may need to
  be updated.

  Previously, a ``route_prefix`` passed to the ``Configurator`` constructor
  was used as-is. As a consequence, the internal route names generated by
  ``config.add_static_view`` for such a prefix with a leading slash change
  from, for example, ``__/users/static/`` to ``__users/static/``, matching the
  names generated for a prefix set by ``config.include``.
  See https://github.com/Pylons/pyramid/issues/3758

- Drop support for Python 3.10, which reached end-of-life in October 2026.
  See https://github.com/Pylons/pyramid/pull/3840

- Drop testing on PyPy 3.11 in favor of PyPy 3.12.
  See https://github.com/Pylons/pyramid/pull/3840

- ``setuptools`` has been removed as a dependency.
  If your application depends on ``setuptools``, be sure to add it as a direct dependency, specifying ``setuptools<82`` if you need ``pkg_resources``.
  If ``pkg_resources`` is present, Pyramid will register :ref:`asset overrides <overriding_assets_section>` as it has done previously.
  See https://github.com/Pylons/pyramid/pull/3847

- Assets are now loaded with ``importlib.resources`` instead of setuptools' ``pkg_resources``.
  Unlike the setuptools implementation, Pyramid does not hook into the machinery of ``importlib.resources`` and direct usage of the ``importlib.resources`` APIs will not honor :ref:`asset overrides <overriding_assets_section>`.
  Please use the new :ref:`asset APIs <accessing_assets>` for loading assets within your application.
  See https://github.com/Pylons/pyramid/pull/3843

- ``pyramid.path.PkgResourcesAssetDescriptor`` is now an alias of ``pyramid.path.ImportlibResourcesAssetDescriptor``.
  See https://github.com/Pylons/pyramid/pull/3843

Deprecations
------------

- Deprecate ``pyramid.util.DottedNameResolver`` in favor of
  ``pyramid.path.DottedNameResolver``.
  See https://github.com/Pylons/pyramid/pull/3837

- Deprecate ``pyramid.path.PkgResourcesAssetDescriptor``.
  See https://github.com/Pylons/pyramid/pull/3843

- Deprecate ``pyramid.asset.resolve_asset_spec``.
  Use the new :ref:`asset APIs <accessing_assets>` instead, which accept asset specifications directly and can make parsing specification strings unnecessary in many cases.
  See https://github.com/Pylons/pyramid/pull/3849

- Deprecate ``pyramid.resource``.
  This has been a non-API backwards compatibility shim since Pyramid 1.0; importing it will now trigger a warning.
  See https://github.com/Pylons/pyramid/pull/3849

- Deprecate APIs that access package contents via filesystem paths.
  The package may not exist on the filesystem and may need to be unpacked to a temporary directory, so the new :ref:`asset APIs <accessing_assets>` are preferred.

  - Deprecate ``pyramid.asset.asset_spec_from_abspath``.
    There is no direct replacement.
    See https://github.com/Pylons/pyramid/pull/3849

  - Deprecate ``pyramid.asset.abspath_from_asset_spec``.
    Use :meth:`pyramid.interfaces.IAssetDescriptor.abspath` instead, e.g., ``request.resolve_asset(spec).abspath()``.
    See https://github.com/Pylons/pyramid/pull/3849

  - Deprecate ``pyramid.path.caller_path``.
    There is no direct replacement.
    See https://github.com/Pylons/pyramid/pull/3873

  - Deprecate ``pyramid.path.package_path``.
    If a path is still necessary, use ``str(pyramid.path.ref_filename(importlib.resources.files(pkg)))``.
    See https://github.com/Pylons/pyramid/pull/3873

Documentation Changes
---------------------

- Improve rendering of API Documentation by removing the prefixes to APIs in the sidebar.
  See https://github.com/Pylons/pyramid/pull/3834

- Set ``requires-python = ">=3.11"`` in the ``pyproject.toml`` of the wiki and wiki2 tutorial projects, to match Pyramid and ``pyramid-cookiecutter-starter``.
  They previously still allowed Python 3.8.

- Fix broken cross-references throughout the narrative docs and API docstrings, which rendered as unlinked text.
  Add missing API documentation for ``Configurator.add_cache_buster``, ``Configurator.set_response_factory``, ``Configurator.package_name``, ``Configurator.root_package``, ``pyramid.exceptions.ConfigurationConflictError``, ``pyramid.httpexceptions.HTTPSuccessful``, ``pyramid.httpexceptions.HTTPImATeapot``, ``pyramid.authorization.Allow``, ``pyramid.authorization.Deny``, ``pyramid.i18n.TranslationString``, ``pyramid.interfaces.IRequest``, ``pyramid.interfaces.IExecutionPolicy``, ``pyramid.traversal.traversal_path_info``, ``pyramid.testing.DummySecurityPolicy`` and ``pyramid.request.RequestLocalCache.NO_VALUE``.
  The old "What's New" documents and the change history refer to APIs that no longer exist, so they opt out of reference checks with an ``:ignore-missing-references:`` field instead of being rewritten.
  See https://github.com/Pylons/pyramid/pull/3870, https://github.com/Pylons/pyramid/pull/3871 and https://github.com/Pylons/pyramid/pull/3872

- Build the docs with Sphinx's nitpicky mode in the ``docs`` and ``pdf`` tox environments, so new broken references fail the build.
  See https://github.com/Pylons/pyramid/pull/3872
