What's New in Pyramid 2.2
=========================

This article explains the new features in :app:`Pyramid` version 2.2 as compared to its predecessor, :app:`Pyramid` 2.1.
It also documents backwards incompatibilities between the two versions and deprecations added to :app:`Pyramid` 2.2, as well as software dependency changes and notable documentation additions.

Major Feature Additions
-----------------------

- Add support for Python 3.15.
  See https://github.com/Pylons/pyramid/pull/3840

- Remove ``setuptools`` as a dependency.
  Assets are now loaded with :mod:`importlib.resources` instead of setuptools' ``pkg_resources``.
  See https://github.com/Pylons/pyramid/pull/3843 and https://github.com/Pylons/pyramid/pull/3847

- Add :meth:`pyramid.config.Configurator.resolve_asset` and :meth:`pyramid.request.Request.resolve_asset` for :ref:`accessing assets <accessing_assets>` in a way that honors :ref:`asset overrides <overriding_assets_section>`.
  Each returns a :class:`pyramid.interfaces.IAssetDescriptor`.
  See https://github.com/Pylons/pyramid/pull/3815

- Add asset specification support to :class:`pyramid.response.FileResponse`.
  See https://github.com/Pylons/pyramid/pull/3836

Minor Feature Additions
-----------------------

- Speed up configuration conflict resolution during :meth:`pyramid.config.Configurator.commit` and :meth:`pyramid.config.Configurator.make_wsgi_app`.
  Resolution was quadratic in the number of actions and slowed startup noticeably for applications with thousands of routes and views.
  Thanks to Russell Ballestrini for the original patch.
  See https://github.com/Pylons/pyramid/pull/3850

- Add exceptions raised at runtime when an application uses a feature it never configured.
  Each subclasses :class:`pyramid.exceptions.ConfigurationError` and also inherits the exception raised there before, so existing ``except`` clauses keep working:

  - :class:`pyramid.exceptions.MissingSessionFactoryError` (an :exc:`AttributeError`) from :attr:`pyramid.request.Request.session` and the default CSRF storage policy when no session factory is registered.

  - :class:`pyramid.exceptions.MissingRouteError` (a :exc:`KeyError`) when generating a URL for an unknown route name, available as ``route_name``.

  - :class:`pyramid.exceptions.MissingStaticViewError` (a :exc:`ValueError`) when generating a static URL that no static view serves.
    The requested path is available as ``path``.

  - :class:`pyramid.exceptions.MissingRendererFactoryError` (a :exc:`ValueError`) when no renderer factory is registered for a renderer name or extension, available as ``renderer_type``.

  See https://github.com/Pylons/pyramid/issues/3627

- The ``pserve``, ``prequest``, ``proutes``, ``pshell``, ``ptweens`` and ``pviews`` scripts now print an error message and exit with status ``1``, instead of printing a traceback, when the config file does not exist or the config URI cannot be loaded by ``plaster``.
  See https://github.com/Pylons/pyramid/pull/3766

- Route patterns are now normalized by :meth:`pyramid.config.Configurator.add_route` to begin with exactly one leading slash, so the pattern reported by :attr:`pyramid.interfaces.IRoute.pattern`, introspection, and ``proutes`` is always absolute from the application root.
  See `Backward Incompatibilities`_ for details.
  See https://github.com/Pylons/pyramid/pull/3851

- The ``route_prefix`` argument of :class:`pyramid.config.Configurator`, :meth:`pyramid.config.Configurator.include`, and :meth:`pyramid.config.Configurator.route_prefix_context` is now normalized consistently to begin with exactly one leading slash, keeping a trailing slash if supplied.
  This makes ``inherit_slash=True`` work with a ``route_prefix`` as documented.
  See `Backward Incompatibilities`_ for details.
  See https://github.com/Pylons/pyramid/pull/3853

- URLs generated for a route whose pattern has a ``*stararg`` immediately preceded by a slash, such as ``/foo/*traverse``, no longer contain a duplicated slash when the remainder starts with a slash.
  :meth:`pyramid.request.Request.route_url` with ``traverse='/a/b'`` now generates ``/foo/a/b`` instead of ``/foo//a/b``, and :meth:`pyramid.request.Request.resource_url` with a ``route_name`` generates ``/foo/a/b/`` instead of ``/foo//a/b/``.
  A route pattern of ``/*traverse`` no longer generates a scheme-relative URL such as ``//a/b``.
  Patterns such as ``/foo*traverse``, whose stararg is not preceded by a slash, are unchanged.
  See https://github.com/Pylons/pyramid/issues/1278

Deprecations
------------

- Deprecate ``pyramid.util.DottedNameResolver`` in favor of :class:`pyramid.path.DottedNameResolver`.
  See https://github.com/Pylons/pyramid/pull/3837

- Deprecate ``pyramid.path.PkgResourcesAssetDescriptor``.
  See https://github.com/Pylons/pyramid/pull/3843

- Deprecate ``pyramid.asset.resolve_asset_spec``.
  Use :meth:`pyramid.request.Request.resolve_asset` or :meth:`pyramid.config.Configurator.resolve_asset` instead, which accept asset specifications directly and can make parsing specification strings unnecessary in many cases.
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

Backward Incompatibilities
--------------------------

- Drop support for Python 3.10, which reached end-of-life in October 2026.
  Drop testing on PyPy 3.11 in favor of PyPy 3.12.
  See https://github.com/Pylons/pyramid/pull/3840

- ``setuptools`` has been removed as a dependency.
  If your application depends on ``setuptools``, be sure to add it as a direct dependency, specifying ``setuptools<82`` if you need ``pkg_resources``.
  If ``pkg_resources`` is present, Pyramid will register :ref:`asset overrides <overriding_assets_section>` as it has done previously.
  See https://github.com/Pylons/pyramid/pull/3847

- Direct usage of the :mod:`importlib.resources` APIs will not honor :ref:`asset overrides <overriding_assets_section>`.
  Please use :meth:`pyramid.request.Request.resolve_asset` or :meth:`pyramid.config.Configurator.resolve_asset` for loading assets within your application.
  See https://github.com/Pylons/pyramid/pull/3843

- ``pyramid.path.PkgResourcesAssetDescriptor`` is now an alias of ``pyramid.path.ImportlibResourcesAssetDescriptor``.
  See https://github.com/Pylons/pyramid/pull/3843

- Route patterns are now normalized by :meth:`pyramid.config.Configurator.add_route` to begin with exactly one leading slash.
  For example, ``config.add_route('idea', 'ideas/{idea}')`` now reports a pattern of ``/ideas/{idea}`` via :attr:`pyramid.interfaces.IRoute.pattern`, introspection, and ``proutes``.
  Matching and URL generation are unchanged.
  See https://github.com/Pylons/pyramid/pull/3851

- The ``route_prefix`` argument of :class:`pyramid.config.Configurator`, :meth:`pyramid.config.Configurator.include`, and :meth:`pyramid.config.Configurator.route_prefix_context` is now normalized consistently: it begins with exactly one leading slash, and a trailing slash, if supplied, is kept.
  Routes added with ``inherit_slash=True`` under a ``route_prefix`` with a trailing slash now match only with the trailing slash.
  See https://github.com/Pylons/pyramid/issues/3758

Documentation Enhancements
--------------------------

- Improve rendering of API Documentation by removing the prefixes to APIs in the sidebar.
  See https://github.com/Pylons/pyramid/pull/3834

- Fix broken cross-references throughout the narrative docs and API docstrings, which rendered as unlinked text.
  Add missing API documentation for :meth:`pyramid.config.Configurator.add_cache_buster`, :meth:`pyramid.config.Configurator.set_response_factory`, :attr:`pyramid.config.Configurator.package_name`, :attr:`pyramid.config.Configurator.root_package`, :class:`pyramid.exceptions.ConfigurationConflictError`, :class:`pyramid.httpexceptions.HTTPSuccessful`, :class:`pyramid.httpexceptions.HTTPImATeapot`, :data:`pyramid.authorization.Allow`, :data:`pyramid.authorization.Deny`, :class:`pyramid.i18n.TranslationString`, :class:`pyramid.interfaces.IRequest`, :class:`pyramid.interfaces.IExecutionPolicy`, :func:`pyramid.traversal.traversal_path_info`, :class:`pyramid.testing.DummySecurityPolicy` and :attr:`pyramid.request.RequestLocalCache.NO_VALUE`.
  See https://github.com/Pylons/pyramid/pull/3870, https://github.com/Pylons/pyramid/pull/3871 and https://github.com/Pylons/pyramid/pull/3872

- Build the docs with Sphinx's nitpicky mode, so new broken references fail the build.
  See https://github.com/Pylons/pyramid/pull/3872

- Set ``requires-python = ">=3.11"`` in the ``pyproject.toml`` of the wiki and wiki2 tutorial projects, to match :app:`Pyramid` and ``pyramid-cookiecutter-starter``.
  They previously still allowed Python 3.8.
