import os
import pathlib
import unittest

from pyramid import testing

here = os.path.abspath(os.path.dirname(__file__))


class TestCallerPath(unittest.TestCase):
    def _callFUT(self, path, level=2):
        with self.assertWarns(DeprecationWarning):
            from pyramid.path import caller_path

        return caller_path(path, level)

    def test_isabs(self):
        path = os.path.abspath('/a/b/c')
        result = self._callFUT(path)
        self.assertEqual(result, path)

    def test_pkgrelative(self):
        import os

        result = self._callFUT('a/b/c')
        self.assertEqual(result, os.path.join(here, 'a/b/c'))


class TestCallerModule(unittest.TestCase):
    def _callFUT(self, *arg, **kw):
        from pyramid.path import caller_module

        return caller_module(*arg, **kw)

    def test_it_level_1(self):
        from . import test_path

        result = self._callFUT(1)
        self.assertEqual(result, test_path)

    def test_it_level_2(self):
        from . import test_path

        result = self._callFUT(2)
        self.assertEqual(result, test_path)

    def test_it_level_3(self):
        from . import test_path

        result = self._callFUT(3)
        self.assertNotEqual(result, test_path)

    def test_it_no___name__(self):
        class DummyFrame:
            f_globals = {}

        class DummySys:
            def _getframe(self, level):
                return DummyFrame()

            modules = {'__main__': 'main'}

        dummy_sys = DummySys()
        result = self._callFUT(3, sys=dummy_sys)
        self.assertEqual(result, 'main')


class TestCallerPackage(unittest.TestCase):
    def _callFUT(self, *arg, **kw):
        from pyramid.path import caller_package

        return caller_package(*arg, **kw)

    def test_it_level_1(self):
        import tests

        result = self._callFUT(1)
        self.assertEqual(result, tests)

    def test_it_level_2(self):
        import tests

        result = self._callFUT(2)
        self.assertEqual(result, tests)

    def test_it_level_3(self):
        import unittest

        result = self._callFUT(3)
        self.assertEqual(result, unittest)

    def test_it_package(self):
        import tests

        def dummy_caller_module(*arg):
            return tests

        result = self._callFUT(1, caller_module=dummy_caller_module)
        self.assertEqual(result, tests)


class TestPackagePath(unittest.TestCase):
    def setUp(self):
        from pyramid.path import _package_path

        _package_path.cache_clear()

    def _callFUT(self, package):
        with self.assertWarns(DeprecationWarning):
            from pyramid.path import package_path

        return package_path(package)

    def test_it_package(self):
        import tests

        package = DummyPackageOrModule(tests)
        result = self._callFUT(package)
        self.assertEqual(result, package.package_path)

    def test_it_module(self):
        from . import test_path

        module = DummyPackageOrModule(test_path)
        result = self._callFUT(module)
        self.assertEqual(result, module.package_path)

    def test_cached(self):
        from pyramid.path import _package_path
        import tests
        import tests.test_path

        first = self._callFUT(tests)
        second = self._callFUT(tests.test_path)  # same package
        self.assertEqual(first, second)
        info = _package_path.cache_info()
        self.assertEqual((info.misses, info.hits), (1, 1))


class TestPackageOf(unittest.TestCase):
    def _callFUT(self, package):
        from pyramid.path import package_of

        return package_of(package)

    def test_it_package(self):
        import tests

        package = DummyPackageOrModule(tests)
        result = self._callFUT(package)
        self.assertEqual(result, tests)

    def test_it_module(self):
        import tests
        import tests.test_path

        package = DummyPackageOrModule(tests.test_path)
        result = self._callFUT(package)
        self.assertEqual(result, tests)


class TestPackageName(unittest.TestCase):
    def _callFUT(self, package):
        from pyramid.path import package_name

        return package_name(package)

    def test_it_package(self):
        import tests

        package = DummyPackageOrModule(tests)
        result = self._callFUT(package)
        self.assertEqual(result, 'tests')

    def test_it_namespace_package(self):
        import tests

        package = DummyNamespacePackage(tests)
        result = self._callFUT(package)
        self.assertEqual(result, 'tests')

    def test_it_module(self):
        from . import test_path

        module = DummyPackageOrModule(test_path)
        result = self._callFUT(module)
        self.assertEqual(result, 'tests')

    def test_it_toplevel_module(self):
        import os

        result = self._callFUT(os)
        self.assertEqual(result, 'os')

    def test_it_no_spec(self):
        import types

        module = types.ModuleType('foo.bar')
        result = self._callFUT(module)
        self.assertEqual(result, 'foo.bar')

    def test_it_None(self):
        result = self._callFUT(None)
        self.assertEqual(result, '__main__')

    def test_it_main(self):
        import __main__

        result = self._callFUT(__main__)
        self.assertEqual(result, '__main__')


class TestRefFilename(unittest.TestCase):
    def _callFUT(self, ref):
        from pyramid.path import ref_filename

        return ref_filename(ref)

    def test_returns_path(self):
        import importlib.resources

        ref = importlib.resources.files('tests') / 'fixtures' / 'minimal.txt'
        path = self._callFUT(ref)
        expected = pathlib.Path(here) / 'fixtures' / 'minimal.txt'
        self.assertEqual(path, expected)


class TestResolver(unittest.TestCase):
    def _getTargetClass(self):
        from pyramid.path import Resolver

        return Resolver

    def _makeOne(self, package):
        return self._getTargetClass()(package)

    def test_get_package_caller_package(self):
        from pyramid.path import CALLER_PACKAGE
        import tests

        self.assertEqual(self._makeOne(CALLER_PACKAGE).get_package(), tests)

    def test_get_package_name_caller_package(self):
        from pyramid.path import CALLER_PACKAGE

        self.assertEqual(
            self._makeOne(CALLER_PACKAGE).get_package_name(), 'tests'
        )

    def test_get_package_string(self):
        import tests

        self.assertEqual(self._makeOne('tests').get_package(), tests)

    def test_get_package_name_string(self):
        self.assertEqual(self._makeOne('tests').get_package_name(), 'tests')


class TestAssetResolver(unittest.TestCase):
    def setUp(self):
        self.config = testing.setUp()

    def tearDown(self):
        testing.tearDown()

    def _getTargetClass(self):
        from pyramid.path import AssetResolver

        return AssetResolver

    def _makeOne(self, package='tests', registry=None):
        return self._getTargetClass()(package, registry)

    def test_ctor_as_package(self):
        import sys

        tests = sys.modules['tests']
        inst = self._makeOne(tests)
        self.assertEqual(inst.package, tests)

    def test_ctor_as_str(self):
        import sys

        tests = sys.modules['tests']
        inst = self._makeOne('tests')
        self.assertEqual(inst.package, tests)

    def test_resolve_abspath(self):
        from pyramid.path import FSAssetDescriptor

        inst = self._makeOne(None)
        r = inst.resolve(os.path.join(here, 'test_asset.py'))
        self.assertEqual(r.__class__, FSAssetDescriptor)
        self.assertTrue(r.exists())

    def test_resolve_absspec(self):
        from pyramid.path import ImportlibResourcesAssetDescriptor

        inst = self._makeOne(None)
        r = inst.resolve('tests:test_asset.py')
        self.assertEqual(r.__class__, ImportlibResourcesAssetDescriptor)
        self.assertTrue(r.exists())

    def test_resolve_relspec_with_pkg(self):
        from pyramid.path import ImportlibResourcesAssetDescriptor

        inst = self._makeOne('tests')
        r = inst.resolve('test_asset.py')
        self.assertEqual(r.__class__, ImportlibResourcesAssetDescriptor)
        self.assertTrue(r.exists())

    def test_resolve_relspec_no_package(self):
        inst = self._makeOne(None)
        self.assertRaises(ValueError, inst.resolve, 'test_asset.py')

    def test_resolve_relspec_caller_package(self):
        from pyramid.path import (
            CALLER_PACKAGE,
            ImportlibResourcesAssetDescriptor,
        )

        inst = self._makeOne(CALLER_PACKAGE)
        r = inst.resolve('test_asset.py')
        self.assertEqual(r.__class__, ImportlibResourcesAssetDescriptor)
        self.assertTrue(r.exists())

    def test_resolve_with_overrides(self):
        from pyramid.config.assets import PackageAssetSource, PackageOverrides
        from pyramid.interfaces import IPackageOverrides
        import tests

        overrides = PackageOverrides(tests)
        source = PackageAssetSource('tests', 'fixtures/nonminimal.txt')
        overrides.insert('fixtures/minimal.txt', source)

        self.config.registry.registerUtility(
            overrides, IPackageOverrides, name='tests'
        )

        inst = self._makeOne(registry=self.config.registry)
        r = inst.resolve('tests:fixtures/minimal.txt')
        self.assertEqual(r.absspec(), 'tests:fixtures/nonminimal.txt')

    def test_resolve_with_overrides_threadlocal(self):
        from pyramid.config.assets import PackageAssetSource, PackageOverrides
        from pyramid.interfaces import IPackageOverrides
        import tests

        overrides = PackageOverrides(tests)
        source = PackageAssetSource('tests', 'fixtures/nonminimal.txt')
        overrides.insert('fixtures/minimal.txt', source)

        self.config.registry.registerUtility(
            overrides, IPackageOverrides, name='tests'
        )

        inst = self._makeOne()
        r = inst.resolve('tests:fixtures/minimal.txt')
        self.assertEqual(r.absspec(), 'tests:fixtures/nonminimal.txt')


class TestImportlibResourcesAssetDescriptor(unittest.TestCase):
    def _getTargetClass(self):
        from pyramid.path import ImportlibResourcesAssetDescriptor

        return ImportlibResourcesAssetDescriptor

    def _makeOne(
        self, pkg='tests', path='fixtures/minimal.txt', overrides=None
    ):
        return self._getTargetClass()(pkg, path, overrides=overrides)

    def _makeOverrides(self, pkg_name='tests', overrides=None):
        from importlib import import_module

        from pyramid.config.assets import PackageAssetSource, PackageOverrides

        pkg = import_module(pkg_name)
        inst = PackageOverrides(pkg)
        if overrides is None:
            source = PackageAssetSource(pkg_name, 'fixtures/nonminimal.txt')
            inst.insert('fixtures/minimal.txt', source)
        else:
            for path, source in overrides:
                source = PackageAssetSource(pkg_name, source)
                inst.insert(path, source)
        return inst

    def test_class_conforms_to_IAssetDescriptor(self):
        from zope.interface.verify import verifyClass

        from pyramid.interfaces import IAssetDescriptor

        verifyClass(IAssetDescriptor, self._getTargetClass())

    def test_instance_conforms_to_IAssetDescriptor(self):
        from zope.interface.verify import verifyObject

        from pyramid.interfaces import IAssetDescriptor

        verifyObject(IAssetDescriptor, self._makeOne())

    def test_origspec(self):
        inst = self._makeOne()
        self.assertEqual(inst.origspec(), 'tests:fixtures/minimal.txt')

    def test_origspec_with_overrides(self):
        # Overrides should not change output.
        overrides = self._makeOverrides()
        inst = self._makeOne(overrides=overrides)
        self.assertEqual(inst.origspec(), 'tests:fixtures/minimal.txt')

    def test_absspec(self):
        inst = self._makeOne()
        self.assertEqual(inst.absspec(), 'tests:fixtures/minimal.txt')

    def test_absspec_with_overrides(self):
        overrides = self._makeOverrides()
        inst = self._makeOne(overrides=overrides)
        self.assertEqual(inst.absspec(), 'tests:fixtures/nonminimal.txt')

    def test_absspec_with_overrides_no_override(self):
        overrides = self._makeOverrides()
        inst = self._makeOne(path='fixtures/minimal.xml', overrides=overrides)
        self.assertEqual(inst.absspec(), 'tests:fixtures/minimal.xml')

    def test_abspath(self):
        inst = self._makeOne()
        expected = str(pathlib.Path(here) / 'fixtures' / 'minimal.txt')
        self.assertEqual(inst.abspath(), expected)

    def test_abspath_with_overrides(self):
        overrides = self._makeOverrides()
        inst = self._makeOne(overrides=overrides)
        expected = str(pathlib.Path(here) / 'fixtures' / 'nonminimal.txt')
        self.assertEqual(inst.abspath(), expected)

    def test_abspath_with_overrides_no_override(self):
        overrides = self._makeOverrides()
        inst = self._makeOne(path='fixtures/minimal.xml', overrides=overrides)
        expected = str(pathlib.Path(here) / 'fixtures' / 'minimal.xml')
        self.assertEqual(inst.abspath(), expected)

    def test_stream(self):
        from importlib.resources import files

        inst = self._makeOne()
        with inst.stream() as stream:
            data = stream.read()
        expected = files('tests').joinpath('fixtures/minimal.txt').read_bytes()
        self.assertEqual(data, expected)

    def test_stream_with_overrides(self):
        from importlib.resources import files

        overrides = self._makeOverrides()
        inst = self._makeOne(overrides=overrides)
        with inst.stream() as stream:
            data = stream.read()
        expected = (
            files('tests').joinpath('fixtures/nonminimal.txt').read_bytes()
        )
        self.assertEqual(data, expected)

    def test_stream_with_overrides_no_override(self):
        from importlib.resources import files

        overrides = self._makeOverrides()
        inst = self._makeOne(path='fixtures/minimal.xml', overrides=overrides)
        with inst.stream() as stream:
            data = stream.read()
        expected = files('tests').joinpath('fixtures/minimal.xml').read_bytes()
        self.assertEqual(data, expected)

    def test_isdir(self):
        inst = self._makeOne(path='fixtures/')
        self.assertTrue(inst.isdir())

    def test_isdir_file(self):
        inst = self._makeOne()
        self.assertFalse(inst.isdir())

    def test_isdir_with_overrides(self):
        overrides = self._makeOverrides(
            overrides=[('fixtures/minimal.txt', 'fixtures/static/')]
        )
        inst = self._makeOne(overrides=overrides)
        self.assertTrue(inst.isdir())

    def test_isdir_with_overrides_no_override(self):
        overrides = self._makeOverrides(
            overrides=[('fixtures/nonminimal.txt', 'fixtures/static/')]
        )
        inst = self._makeOne(overrides=overrides)
        self.assertFalse(inst.isdir())

    def test_listdir(self):
        inst = self._makeOne(path='fixtures/')
        self.assertIn('minimal.txt', inst.listdir())

    def test_listdir_with_overrides(self):
        overrides = self._makeOverrides(
            overrides=[('fixtures/static/', 'fixtures/')]
        )
        inst = self._makeOne(path='fixtures/static/', overrides=overrides)
        self.assertIn('minimal.txt', inst.listdir())

    def test_listdir_with_overrides_no_override(self):
        overrides = self._makeOverrides(
            overrides=[('fixtures/static/subdir/', 'fixtures/static/')]
        )
        inst = self._makeOne(path='fixtures/', overrides=overrides)
        self.assertIn('minimal.txt', inst.listdir())

    def test_exists(self):
        inst = self._makeOne()
        self.assertTrue(inst.exists())

    def test_exists_no_exists(self):
        inst = self._makeOne(path='fixtures/noexists.txt')
        self.assertFalse(inst.exists())

    def test_exists_with_overrides(self):
        overrides = self._makeOverrides(
            overrides=[('fixtures/nonexist.txt', 'fixtures/minimal.txt')]
        )
        inst = self._makeOne(path='fixtures/nonexist.txt', overrides=overrides)
        self.assertTrue(inst.exists())


class TestFSAssetDescriptor(unittest.TestCase):
    def _getTargetClass(self):
        from pyramid.path import FSAssetDescriptor

        return FSAssetDescriptor

    def _makeOne(self, path=os.path.join(here, 'test_asset.py')):
        return self._getTargetClass()(path)

    def test_class_conforms_to_IAssetDescriptor(self):
        from zope.interface.verify import verifyClass

        from pyramid.interfaces import IAssetDescriptor

        verifyClass(IAssetDescriptor, self._getTargetClass())

    def test_instance_conforms_to_IAssetDescriptor(self):
        from zope.interface.verify import verifyObject

        from pyramid.interfaces import IAssetDescriptor

        verifyObject(IAssetDescriptor, self._makeOne())

    def test_origspec(self):
        inst = self._makeOne()
        self.assertEqual(inst.origspec(), os.path.join(here, 'test_asset.py'))

    def test_absspec(self):
        inst = self._makeOne()
        self.assertEqual(inst.absspec(), os.path.join(here, 'test_asset.py'))

    def test_abspath(self):
        inst = self._makeOne()
        self.assertEqual(inst.abspath(), os.path.join(here, 'test_asset.py'))

    def test_stream(self):
        inst = self._makeOne()
        s = inst.stream()
        val = s.read()
        s.close()
        self.assertTrue(b'asset' in val)

    def test_isdir_False(self):
        inst = self._makeOne()
        self.assertFalse(inst.isdir())

    def test_isdir_True(self):
        inst = self._makeOne(here)
        self.assertTrue(inst.isdir())

    def test_listdir(self):
        inst = self._makeOne(here)
        self.assertTrue(inst.listdir())

    def test_exists(self):
        inst = self._makeOne()
        self.assertTrue(inst.exists())


class TestDottedNameResolver(unittest.TestCase):
    def _makeOne(self, package=None):
        from pyramid.path import DottedNameResolver

        return DottedNameResolver(package)

    def config_exc(self, func, *arg, **kw):
        try:
            func(*arg, **kw)
        except ValueError as e:
            return e
        else:
            raise AssertionError('Invalid not raised')  # pragma: no cover

    def test_zope_dottedname_style_resolve_builtin(self):
        typ = self._makeOne()
        result = typ._zope_dottedname_style('builtins.str', None)
        self.assertEqual(result, str)

    def test_zope_dottedname_style_resolve_absolute(self):
        typ = self._makeOne()
        result = typ._zope_dottedname_style(
            'tests.test_path.TestDottedNameResolver', None
        )
        self.assertEqual(result, self.__class__)

    def test_zope_dottedname_style_irrresolveable_absolute(self):
        typ = self._makeOne()
        self.assertRaises(
            ImportError,
            typ._zope_dottedname_style,
            'pyramid.test_path.nonexisting_name',
            None,
        )

    def test__zope_dottedname_style_resolve_relative(self):
        import tests

        typ = self._makeOne()
        result = typ._zope_dottedname_style(
            '.test_path.TestDottedNameResolver', tests
        )
        self.assertEqual(result, self.__class__)

    def test__zope_dottedname_style_resolve_relative_leading_dots(self):
        import tests.test_path

        typ = self._makeOne()
        result = typ._zope_dottedname_style(
            '..tests.test_path.TestDottedNameResolver', tests
        )
        self.assertEqual(result, self.__class__)

    def test__zope_dottedname_style_resolve_relative_is_dot(self):
        import tests

        typ = self._makeOne()
        result = typ._zope_dottedname_style('.', tests)
        self.assertEqual(result, tests)

    def test__zope_dottedname_style_irresolveable_relative_is_dot(self):
        typ = self._makeOne()
        e = self.config_exc(typ._zope_dottedname_style, '.', None)
        self.assertEqual(
            e.args[0], "relative name '.' irresolveable without package"
        )

    def test_zope_dottedname_style_resolve_relative_nocurrentpackage(self):
        typ = self._makeOne()
        e = self.config_exc(typ._zope_dottedname_style, '.whatever', None)
        self.assertEqual(
            e.args[0],
            "relative name '.whatever' irresolveable without package",
        )

    def test_zope_dottedname_style_irrresolveable_relative(self):
        import tests

        typ = self._makeOne()
        self.assertRaises(
            ImportError, typ._zope_dottedname_style, '.notexisting', tests
        )

    def test__zope_dottedname_style_resolveable_relative(self):
        import tests

        typ = self._makeOne()
        result = typ._zope_dottedname_style('.', tests)
        self.assertEqual(result, tests)

    def test__zope_dottedname_style_irresolveable_absolute(self):
        typ = self._makeOne()
        self.assertRaises(
            ImportError, typ._zope_dottedname_style, 'pyramid.fudge.bar', None
        )

    def test__zope_dottedname_style_resolveable_absolute(self):
        typ = self._makeOne()
        result = typ._zope_dottedname_style(
            'tests.test_path.TestDottedNameResolver', None
        )
        self.assertEqual(result, self.__class__)

    def test__pkg_resources_style_resolve_absolute(self):
        typ = self._makeOne()
        result = typ._pkg_resources_style(
            'tests.test_path:TestDottedNameResolver', None
        )
        self.assertEqual(result, self.__class__)

    def test__pkg_resources_style_irrresolveable_absolute(self):
        typ = self._makeOne()
        self.assertRaises(
            ImportError, typ._pkg_resources_style, 'tests:nonexisting', None
        )

    def test__pkg_resources_style_resolve_relative(self):
        import tests

        typ = self._makeOne()
        result = typ._pkg_resources_style(
            '.test_path:TestDottedNameResolver', tests
        )
        self.assertEqual(result, self.__class__)

    def test__pkg_resources_style_resolve_relative_is_dot(self):
        import tests

        typ = self._makeOne()
        result = typ._pkg_resources_style('.', tests)
        self.assertEqual(result, tests)

    def test__pkg_resources_style_resolve_relative_nocurrentpackage(self):
        typ = self._makeOne()
        self.assertRaises(
            ValueError, typ._pkg_resources_style, '.whatever', None
        )

    def test__pkg_resources_style_irrresolveable_relative(self):
        import pyramid

        typ = self._makeOne()
        self.assertRaises(
            ImportError, typ._pkg_resources_style, ':notexisting', pyramid
        )

    def test_resolve_not_a_string(self):
        typ = self._makeOne()
        e = self.config_exc(typ.resolve, None)
        self.assertEqual(e.args[0], 'None is not a string')

    def test_resolve_using_pkgresources_style(self):
        typ = self._makeOne()
        result = typ.resolve('tests.test_path:TestDottedNameResolver')
        self.assertEqual(result, self.__class__)

    def test_resolve_using_zope_dottedname_style(self):
        typ = self._makeOne()
        result = typ.resolve('tests.test_path:TestDottedNameResolver')
        self.assertEqual(result, self.__class__)

    def test_resolve_missing_raises(self):
        typ = self._makeOne()
        self.assertRaises(ImportError, typ.resolve, 'cant.be.found')

    def test_resolve_caller_package(self):
        from pyramid.path import CALLER_PACKAGE

        typ = self._makeOne(CALLER_PACKAGE)
        self.assertEqual(
            typ.resolve('.test_path.TestDottedNameResolver'), self.__class__
        )

    def test_maybe_resolve_caller_package(self):
        from pyramid.path import CALLER_PACKAGE

        typ = self._makeOne(CALLER_PACKAGE)
        self.assertEqual(
            typ.maybe_resolve('.test_path.TestDottedNameResolver'),
            self.__class__,
        )

    def test_ctor_string_module_resolveable(self):
        import tests

        typ = self._makeOne('tests.test_path')
        self.assertEqual(typ.package, tests)

    def test_ctor_string_package_resolveable(self):
        import tests

        typ = self._makeOne('tests')
        self.assertEqual(typ.package, tests)

    def test_ctor_string_irresolveable(self):
        self.assertRaises(ValueError, self._makeOne, 'cant.be.found')

    def test_ctor_module(self):
        import tests

        from . import test_path

        typ = self._makeOne(test_path)
        self.assertEqual(typ.package, tests)

    def test_ctor_package(self):
        import tests

        typ = self._makeOne(tests)
        self.assertEqual(typ.package, tests)

    def test_ctor_None(self):
        typ = self._makeOne(None)
        self.assertEqual(typ.package, None)


class DummyPkgResource:
    pass


class DummyPackageOrModule:
    def __init__(self, real_package_or_module):
        import os

        self.__name__ = real_package_or_module.__name__
        self.package_path = os.path.dirname(
            os.path.abspath(real_package_or_module.__file__)
        )
        self.__file__ = real_package_or_module.__file__
        self.__spec__ = real_package_or_module.__spec__


class DummyNamespacePackage:
    """Has no __file__ attribute and a spec with no loader."""

    def __init__(self, real_package_or_module):
        from importlib.machinery import ModuleSpec

        self.__name__ = real_package_or_module.__name__
        self.__spec__ = ModuleSpec(self.__name__, None, is_package=True)
        import os

        self.package_path = os.path.dirname(
            os.path.abspath(real_package_or_module.__file__)
        )
