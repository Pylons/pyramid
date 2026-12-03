from collections import OrderedDict
import unittest


class TestBWCompat(unittest.TestCase):
    def test_bwcompat_notfound(self):
        from pyramid.exceptions import NotFound as one
        from pyramid.httpexceptions import HTTPNotFound as two

        self.assertTrue(one is two)

    def test_bwcompat_forbidden(self):
        from pyramid.exceptions import Forbidden as one
        from pyramid.httpexceptions import HTTPForbidden as two

        self.assertTrue(one is two)


class TestBadCSRFOrigin(unittest.TestCase):
    def test_response_equivalence(self):
        from pyramid.exceptions import BadCSRFOrigin
        from pyramid.httpexceptions import HTTPBadRequest

        self.assertTrue(isinstance(BadCSRFOrigin(), HTTPBadRequest))
        self.assertEqual(BadCSRFOrigin().status, HTTPBadRequest().status)


class TestBadCSRFToken(unittest.TestCase):
    def test_response_equivalence(self):
        from pyramid.exceptions import BadCSRFToken
        from pyramid.httpexceptions import HTTPBadRequest

        self.assertTrue(isinstance(BadCSRFToken(), HTTPBadRequest))
        self.assertEqual(BadCSRFToken().status, HTTPBadRequest().status)


class TestNotFound(unittest.TestCase):
    def _makeOne(self, message):
        from pyramid.exceptions import NotFound

        return NotFound(message)

    def test_it(self):
        from pyramid.interfaces import IExceptionResponse

        e = self._makeOne('notfound')
        self.assertTrue(IExceptionResponse.providedBy(e))
        self.assertEqual(e.status, '404 Not Found')
        self.assertEqual(e.message, 'notfound')

    def test_response_equivalence(self):
        from pyramid.exceptions import NotFound
        from pyramid.httpexceptions import HTTPNotFound

        self.assertTrue(NotFound is HTTPNotFound)


class TestForbidden(unittest.TestCase):
    def _makeOne(self, message):
        from pyramid.exceptions import Forbidden

        return Forbidden(message)

    def test_it(self):
        from pyramid.interfaces import IExceptionResponse

        e = self._makeOne('forbidden')
        self.assertTrue(IExceptionResponse.providedBy(e))
        self.assertEqual(e.status, '403 Forbidden')
        self.assertEqual(e.message, 'forbidden')

    def test_response_equivalence(self):
        from pyramid.exceptions import Forbidden
        from pyramid.httpexceptions import HTTPForbidden

        self.assertTrue(Forbidden is HTTPForbidden)


class TestConfigurationConflictError(unittest.TestCase):
    def _makeOne(self, conflicts):
        from pyramid.exceptions import ConfigurationConflictError

        return ConfigurationConflictError(conflicts)

    def test_str(self):
        conflicts = OrderedDict()
        conflicts['a'] = ('1', '2', '3')
        conflicts['b'] = ('4', '5', '6')
        exc = self._makeOne(conflicts)
        self.assertEqual(
            str(exc),
            """\
Conflicting configuration actions
  For: a
    1
    2
    3
  For: b
    4
    5
    6""",
        )

    def test_non_sortable_discriminators_in_str(self):
        conflicts = OrderedDict()
        conflicts['a'] = ('1', '2', '3')
        conflicts[None] = ('4', '5', '6')
        exc = self._makeOne(conflicts)
        self.assertEqual(
            str(exc),
            """\
Conflicting configuration actions
  For: a
    1
    2
    3
  For: None
    4
    5
    6""",
        )


class TestConfigurationExecutionError(unittest.TestCase):
    def _makeOne(self, etype, evalue, info):
        from pyramid.exceptions import ConfigurationExecutionError

        return ConfigurationExecutionError(etype, evalue, info)

    def test_str(self):
        exc = self._makeOne('etype', 'evalue', 'info')
        self.assertEqual(str(exc), 'etype: evalue\n  in:\n  info')


class TestMissingErrors(unittest.TestCase):
    def _check(self, exc, legacy_base, message, **attrs):
        import pickle

        from pyramid.exceptions import ConfigurationError

        self.assertIsInstance(exc, ConfigurationError)
        self.assertIsInstance(exc, legacy_base)
        # str() matches the builtin exception raised before
        self.assertEqual(str(exc), str(legacy_base(message)))
        for name, value in attrs.items():
            self.assertEqual(getattr(exc, name), value)

        copy = pickle.loads(pickle.dumps(exc))
        self.assertIs(type(copy), type(exc))
        self.assertEqual(str(copy), str(exc))
        for name, value in attrs.items():
            self.assertEqual(getattr(copy, name), value)

    def test_session_factory(self):
        from pyramid.exceptions import MissingSessionFactoryError

        self._check(MissingSessionFactoryError('msg'), AttributeError, 'msg')

    def test_route(self):
        from pyramid.exceptions import MissingRouteError

        self._check(
            MissingRouteError('home'),
            KeyError,
            'No such route named home',
            route_name='home',
        )

    def test_static_view(self):
        from pyramid.exceptions import MissingStaticViewError

        self._check(
            MissingStaticViewError('pkg:static/x.css'),
            ValueError,
            'No static URL definition matching pkg:static/x.css',
            path='pkg:static/x.css',
        )

    def test_renderer_factory(self):
        from pyramid.exceptions import MissingRendererFactoryError

        self._check(
            MissingRendererFactoryError('.jinja2'),
            ValueError,
            'No such renderer factory .jinja2',
            renderer_type='.jinja2',
        )


class TestCyclicDependencyError(unittest.TestCase):
    def _makeOne(self, cycles):
        from pyramid.exceptions import CyclicDependencyError

        return CyclicDependencyError(cycles)

    def test___str__(self):
        exc = self._makeOne({'a': ['c', 'd'], 'c': ['a']})
        result = str(exc)
        self.assertTrue("'a' sorts before ['c', 'd']" in result)
        self.assertTrue("'c' sorts before ['a']" in result)
