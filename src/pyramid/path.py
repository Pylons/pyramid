import atexit
from contextlib import ExitStack
import functools
from importlib import import_module
import importlib.resources
import os
import sys
from zope.deprecation import deprecated
from zope.interface import implementer

from pyramid.interfaces import IAssetDescriptor, IPackageOverrides


def caller_path(path, level=2):
    """
    Return an absolute filesystem path for ``path``, resolved relative to
    the directory of the calling package.

    If ``path`` is already absolute, it is returned unchanged.  Otherwise it is
    joined onto the filesystem path of the package that is calling
    ``caller_path`` itself.

    .. deprecated:: 2.2

        Accessing package contents via file paths is discouraged, as the
        package may not exist in the filesystem and need to be unpacked to a
        temporary directory.  There is no direct replacement; consider
        whether the new :ref:`asset APIs <accessing_assets>` can meet your
        needs.
    """
    if not os.path.isabs(path):
        module = caller_module(level + 1)
        prefix = package_path(module)
        path = os.path.join(prefix, path)
    return path


deprecated(
    'caller_path',
    (
        'Accessing package contents via file paths is discouraged, as the '
        'package may not exist in the filesystem and need to be unpacked to a '
        'temporary directory.  There is no direct replacement; consider '
        'whether the new asset APIs can meet your needs.'
    ),
)


def caller_module(level=2, sys=sys):
    module_globals = sys._getframe(level).f_globals
    module_name = module_globals.get('__name__') or '__main__'
    module = sys.modules[module_name]
    return module


def package_name(pkg_or_module):
    """If this function is passed a module, return the dotted Python
    package name of the package in which the module lives.  If this
    function is passed a package, return the dotted Python package
    name of the package itself."""
    if pkg_or_module is None or pkg_or_module.__name__ == '__main__':
        return '__main__'
    spec = getattr(pkg_or_module, '__spec__', None)
    if spec is not None and spec.parent:
        # For a package, ``parent`` is the package's own name.
        return spec.parent
    # Top-level module, or a module without a spec.
    return pkg_or_module.__name__


def package_of(pkg_or_module):
    """Return the package of a module or return the package itself"""
    return import_module(package_name(pkg_or_module))


def caller_package(level=2, caller_module=caller_module):
    # caller_module in arglist for tests
    return package_of(caller_module(level + 1))


def package_path(package_or_module):
    """
    Return the filesystem path of a package or module's directory.

    .. deprecated:: 2.2

        Accessing package contents via file paths is discouraged, as the
        package may not exist in the filesystem and need to be unpacked to a
        temporary directory.  Consider whether the new
        :ref:`asset APIs <accessing_assets>` can meet your needs.  If you
        still need a path, use
        ``str(pyramid.path.ref_filename(importlib.resources.files(pkg)))``.
    """
    return _package_path(package_name(package_or_module))


deprecated(
    'package_path',
    (
        'Accessing package contents via file paths is discouraged, as the '
        'package may not exist in the filesystem and need to be unpacked to a '
        'unpacked to a temporary directory.  Consider whether the new '
        'asset APIs can meet your needs.  If you still need a path, use '
        '``str(pyramid.path.ref_filename('
        'importlib.resources.files(pkg)))``.'
    ),
)


@functools.lru_cache(maxsize=None)
def _package_path(pkg_name):
    pkg_ref = importlib.resources.files(pkg_name)
    return str(ref_filename(pkg_ref))


_exit_stack = ExitStack()
atexit.register(_exit_stack.close)


@functools.lru_cache(maxsize=None)
def ref_filename(ref):
    """Return a filename on the filesystem for the given resource.

    .. note::

        Instead of using this function directly, consider using Pyramid's asset
        APIs as detailed in :ref: `accessing_assets`.

    If the resource does not exist in the filesystem (e.g. in a zipped egg), it
    will be extracted to a temporary directory and cleaned up when the
    application exits.

    :param ref:  A reference pointing to the desired resource.
    :type ref: importlib.resources.abc.Traversable
    :return:  The filename on the filesystem.
    :rtype:  ``pathlib.Path``

    """
    return _exit_stack.enter_context(importlib.resources.as_file(ref))


class _CALLER_PACKAGE:
    def __repr__(self):  # pragma: no cover (for docs)
        return 'pyramid.path.CALLER_PACKAGE'


CALLER_PACKAGE = _CALLER_PACKAGE()


class Resolver:
    def __init__(self, package=CALLER_PACKAGE):
        if package in (None, CALLER_PACKAGE):
            self.package = package
        else:
            if isinstance(package, str):
                try:
                    __import__(package)
                except ImportError:
                    raise ValueError(
                        f'The dotted name {package!r} cannot be imported'
                    )
                package = sys.modules[package]
            self.package = package_of(package)

    def get_package_name(self):
        if self.package is CALLER_PACKAGE:
            package_name = caller_package().__name__
        else:
            package_name = self.package.__name__
        return package_name

    def get_package(self):
        if self.package is CALLER_PACKAGE:
            package = caller_package()
        else:
            package = self.package
        return package


class AssetResolver(Resolver):
    """A class used to resolve an :term:`asset specification` to an
    :term:`asset descriptor`.

    .. versionadded:: 1.3

    The constructor accepts an argument ``package`` which may be any of:

    - A fully qualified (not relative) dotted name to a module or package

    - a Python module or package object

    - The value ``None``

    - The constant value :attr:`pyramid.path.CALLER_PACKAGE`.

    The default value is :attr:`pyramid.path.CALLER_PACKAGE`.

    The ``package`` is used when a relative asset specification is supplied
    to the :meth:`~pyramid.path.AssetResolver.resolve` method.  An asset
    specification without a colon in it is treated as relative.

    If ``package`` is ``None``, the resolver will
    only be able to resolve fully qualified (not relative) asset
    specifications.  Any attempt to resolve a relative asset specification
    will result in an :exc:`ValueError` exception.

    If ``package`` is :attr:`pyramid.path.CALLER_PACKAGE`,
    the resolver will treat relative asset specifications as
    relative to the caller of the :meth:`~pyramid.path.AssetResolver.resolve`
    method.

    If ``package`` is a *module* or *module name* (as opposed to a package or
    package name), its containing package is computed and this
    package is used to derive the package name (all names are resolved relative
    to packages, never to modules).  For example, if the ``package`` argument
    to this type was passed the string ``xml.dom.expatbuilder``, and
    ``template.pt`` is supplied to the
    :meth:`~pyramid.path.AssetResolver.resolve` method, the resulting absolute
    asset spec would be ``xml.minidom:template.pt``, because
    ``xml.dom.expatbuilder`` is a module object, not a package object.

    If ``package`` is a *package* or *package name* (as opposed to a module or
    module name), this package will be used to compute relative
    asset specifications.  For example, if the ``package`` argument to this
    type was passed the string ``xml.dom``, and ``template.pt`` is supplied
    to the :meth:`~pyramid.path.AssetResolver.resolve` method, the resulting
    absolute asset spec would be ``xml.minidom:template.pt``.

    :param package:  The package to use for relative asset specifications.
    :type package:  ``str``, module, ``None``, or
        :attr:`pyramid.path.CALLER_PACKAGE`
    :param registry:  A registry instance, or ``None`` to use the current
        registry.
    :type registry:  :class:`pyramid.registry.Registry` or ``None``
    """

    def __init__(self, package=CALLER_PACKAGE, registry=None):
        super().__init__(package)
        self.registry = registry

    def resolve(self, spec):
        """
        Resolve the asset spec named as ``spec`` to an object that has the
        attributes and methods described in
        :class:`pyramid.interfaces.IAssetDescriptor`.

        .. warning::

            Never pass untrusted input as ``spec``.  It can resolve to any
            file on the file system, exposing source code and secrets.

        If ``spec`` is an absolute filename
        (e.g. ``/path/to/myproject/templates/foo.pt``) or an absolute asset
        spec (e.g. ``myproject:templates.foo.pt``), an asset descriptor is
        returned without taking into account the ``package`` passed to this
        class' constructor.

        If ``spec`` is a *relative* asset specification (an asset
        specification without a ``:`` in it, e.g. ``templates/foo.pt``), the
        ``package`` argument of the constructor is used as the package
        portion of the asset spec.  For example:

        .. code-block:: python

           a = AssetResolver('myproject')
           resolver = a.resolve('templates/foo.pt')
           print(resolver.abspath())
           # -> /path/to/myproject/templates/foo.pt

        If the AssetResolver is constructed without a ``package`` argument of
        ``None``, and a relative asset specification is passed to
        ``resolve``, an :exc:`ValueError` exception is raised.
        """
        if os.path.isabs(spec):
            return FSAssetDescriptor(spec)
        path = spec
        if ':' in path:
            package_name, path = spec.split(':', 1)
        else:
            if self.package is CALLER_PACKAGE:
                package_name = caller_package().__name__
            else:
                package_name = getattr(self.package, '__name__', None)
            if package_name is None:
                raise ValueError(
                    f'relative spec {spec!r} irresolveable without package'
                )

        if self.registry is None:
            # Lazy import to avoid circular dependency.
            from pyramid.threadlocal import get_current_registry

            registry = get_current_registry()
        else:
            registry = self.registry
        overrides = registry.queryUtility(IPackageOverrides, package_name)
        return ImportlibResourcesAssetDescriptor(
            package_name, path, overrides=overrides
        )


class DottedNameResolver(Resolver):
    """A class used to resolve a :term:`dotted Python name` to a package or
    module object.

    .. versionadded:: 1.3

    The constructor accepts a single argument named ``package`` which may be
    any of:

    - A fully qualified (not relative) dotted name to a module or package

    - a Python module or package object

    - The value ``None``

    - The constant value :attr:`pyramid.path.CALLER_PACKAGE`.

    The default value is :attr:`pyramid.path.CALLER_PACKAGE`.

    The ``package`` is used when a relative dotted name is supplied to the
    :meth:`~pyramid.path.DottedNameResolver.resolve` method.  A dotted name
    which has a ``.`` (dot) or ``:`` (colon) as its first character is
    treated as relative.

    If ``package`` is ``None``, the resolver will only be able to resolve
    fully qualified (not relative) names.  Any attempt to resolve a
    relative name will result in an :exc:`ValueError` exception.

    If ``package`` is :attr:`pyramid.path.CALLER_PACKAGE`,
    the resolver will treat relative dotted names as relative to
    the caller of the :meth:`~pyramid.path.DottedNameResolver.resolve`
    method.

    If ``package`` is a *module* or *module name* (as opposed to a package or
    package name), its containing package is computed and this
    package used to derive the package name (all names are resolved relative
    to packages, never to modules).  For example, if the ``package`` argument
    to this type was passed the string ``xml.dom.expatbuilder``, and
    ``.mindom`` is supplied to the
    :meth:`~pyramid.path.DottedNameResolver.resolve` method, the resulting
    import would be for ``xml.minidom``, because ``xml.dom.expatbuilder`` is
    a module object, not a package object.

    If ``package`` is a *package* or *package name* (as opposed to a module or
    module name), this package will be used to relative compute
    dotted names.  For example, if the ``package`` argument to this type was
    passed the string ``xml.dom``, and ``.minidom`` is supplied to the
    :meth:`~pyramid.path.DottedNameResolver.resolve` method, the resulting
    import would be for ``xml.minidom``.
    """

    def resolve(self, dotted):
        """
        This method resolves a dotted name reference to a global Python
        object (an object which can be imported) to the object itself.

        Two dotted name styles are supported:

        - ``pkg_resources``-style dotted names where non-module attributes
          of a package are separated from the rest of the path using a ``:``
          e.g. ``package.module:attr``.

        - ``zope.dottedname``-style dotted names where non-module
          attributes of a package are separated from the rest of the path
          using a ``.`` e.g. ``package.module.attr``.

        These styles can be used interchangeably.  If the supplied name
        contains a ``:`` (colon), the ``pkg_resources`` resolution
        mechanism will be chosen, otherwise the ``zope.dottedname``
        resolution mechanism will be chosen.

        If the ``dotted`` argument passed to this method is not a string, a
        :exc:`ValueError` will be raised.

        When a dotted name cannot be resolved, a :exc:`ValueError` error is
        raised.

        Example:

        .. code-block:: python

           r = DottedNameResolver()
           v = r.resolve('xml') # v is the xml module

        """
        if not isinstance(dotted, str):
            raise ValueError(f'{dotted!r} is not a string')
        package = self.package
        if package is CALLER_PACKAGE:
            package = caller_package()
        return self._resolve(dotted, package)

    def maybe_resolve(self, dotted):
        """
        This method behaves just like
        :meth:`~pyramid.path.DottedNameResolver.resolve`, except if the
        ``dotted`` value passed is not a string, it is simply returned.  For
        example:

        .. code-block:: python

           import xml
           r = DottedNameResolver()
           v = r.maybe_resolve(xml)
           # v is the xml module; no exception raised
        """
        if isinstance(dotted, str):
            package = self.package
            if package is CALLER_PACKAGE:
                package = caller_package()
            return self._resolve(dotted, package)
        return dotted

    def _resolve(self, dotted, package):
        if ':' in dotted:
            return self._pkg_resources_style(dotted, package)
        else:
            return self._zope_dottedname_style(dotted, package)

    def _pkg_resources_style(self, value, package):
        """package.module:attr style"""
        if value.startswith(('.', ':')):
            if not package:
                raise ValueError(
                    f'relative name {value!r} irresolveable without package'
                )
            if value in ['.', ':']:
                value = package.__name__
            else:
                value = package.__name__ + value
        # logic below is similar to importlib.metadata.EntryPoint.load()
        module = value
        attrs = []
        parts = value.split(':', 1)
        if len(parts) == 2:
            module, attrs = parts
            attrs = attrs.split('.')
        module = import_module(module)
        try:
            return functools.reduce(getattr, attrs, module)
        except AttributeError as ex:
            raise ImportError(str(ex))

    def _zope_dottedname_style(self, value, package):
        """package.module.attr style"""
        module = getattr(package, '__name__', None)  # package may be None
        if not module:
            module = None
        if value == '.':
            if module is None:
                raise ValueError(
                    f'relative name {value!r} irresolveable without package'
                )
            name = module.split('.')
        else:
            name = value.split('.')
            if not name[0]:
                if module is None:
                    raise ValueError(
                        'relative name %r irresolveable without '
                        'package' % (value,)
                    )
                module = module.split('.')
                name.pop(0)
                while not name[0]:
                    module.pop()
                    name.pop(0)
                name = module + name

        used = name.pop(0)
        found = __import__(used)
        for n in name:
            used += '.' + n
            try:
                found = getattr(found, n)
            except AttributeError:
                __import__(used)
                found = getattr(found, n)  # pragma: no cover

        return found


@implementer(IAssetDescriptor)
class ImportlibResourcesAssetDescriptor:
    def __init__(self, pkg_name, path, overrides=None):
        self.pkg_name = pkg_name
        self.path = path
        self.overrides = overrides

    def _ref(self):
        return importlib.resources.files(self.pkg_name) / self.path

    def origspec(self):
        return f'{self.pkg_name}:{self.path}'

    def absspec(self):
        if self.overrides is not None:
            spec = self.overrides.get_spec(self.path)
            if spec is not None:
                return spec
        return self.origspec()

    def abspath(self):
        if self.overrides is not None:
            path = self.overrides.get_filename(self.path)
            if path is not None:
                return os.path.normpath(path)
        return os.path.normpath(str(ref_filename(self._ref())))

    def stream(self):
        if self.overrides is not None:
            stream = self.overrides.get_stream(self.path)
            if stream is not None:
                return stream
        return self._ref().open('rb')

    def isdir(self):
        if self.overrides is not None:
            result = self.overrides.isdir(self.path)
            if result is not None:
                return result
        return self._ref().is_dir()

    def listdir(self):
        if self.overrides is not None:
            results = self.overrides.listdir(self.path)
            if results is not None:
                return results
        return [
            str(item.relative_to(self._ref()))
            for item in self._ref().iterdir()
        ]

    def exists(self):
        if self.overrides is not None:
            exists = self.overrides.has_resource(self.path)
            if exists is not None:
                return exists
        return self._ref().exists()


PkgResourcesAssetDescriptor = ImportlibResourcesAssetDescriptor  # bw compat


deprecated(
    'PkgResourcesAssetDescriptor',
    (
        'Due to `pkg_resources` deprecation and removal, '
        '`pyramid.path.PkgResourcesAssetDescriptor` has been replaced with '
        '`pyramid.path.ImportlibResourcesAssetDescriptor`.'
    ),
)


@implementer(IAssetDescriptor)
class FSAssetDescriptor:
    def __init__(self, path):
        self.path = os.path.abspath(path)

    def origspec(self):
        return self.path

    def absspec(self):
        return self.path

    def abspath(self):
        return self.path

    def stream(self):
        return open(self.path, 'rb')

    def isdir(self):
        return os.path.isdir(self.path)

    def listdir(self):
        return os.listdir(self.path)

    def exists(self):
        return os.path.exists(self.path)
